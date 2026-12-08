import os

try:
    from jnius import autoclass, PythonJavaClass, java_method

    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    BillingClient = autoclass('com.android.billingclient.api.BillingClient')
    BillingFlowParams = autoclass('com.android.billingclient.api.BillingFlowParams')
    QueryProductDetailsParams = autoclass('com.android.billingclient.api.QueryProductDetailsParams')
    Product = autoclass('com.android.billingclient.api.QueryProductDetailsParams$Product')
    ProductDetailsParams = autoclass('com.android.billingclient.api.BillingFlowParams$ProductDetailsParams')
    ConsumeParams = autoclass('com.android.billingclient.api.ConsumeParams')
    AcknowledgePurchaseParams = autoclass('com.android.billingclient.api.AcknowledgePurchaseParams')
    ArrayList = autoclass('java.util.ArrayList')
except Exception:
    # กรณีรันบน PC จะสร้างคลาสจำลองไว้กัน Error
    PythonJavaClass = object
    def java_method(sig):
        return lambda f: f

# รายการสินค้าประเภท "ใช้แล้วหมดไป" (ซื้อซ้ำได้เรื่อยๆ เช่น เพชร, แพ็ครายวัน, ช่องการ์ด/สมุน, Battle Pass รายเดือน)
CONSUMABLE_PREFIXES = ("dp_", "dm_", "slot_", "bp_")

_billing_client = None
_on_success_callback = None
_pending_product_id = None


class PurchasesUpdatedListener(PythonJavaClass):
    __javainterfaces__ = ['com/android/billingclient/api/PurchasesUpdatedListener']
    __javacontext__ = 'app'

    @java_method('(Lcom/android/billingclient/api/BillingResult;Ljava/util/List;)V')
    def onPurchasesUpdated(self, billing_result, purchases):
        # ResponseCode 0 = OK (ชำระเงินสำเร็จ)
        if billing_result.getResponseCode() == 0 and purchases is not None:
            for i in range(purchases.size()):
                purchase = purchases.get(i)
                # PurchaseState 1 = PURCHASED
                if purchase.getPurchaseState() == 1:
                    _handle_completed_purchase(purchase)


class BillingClientStateListener(PythonJavaClass):
    __javainterfaces__ = ['com/android/billingclient/api/BillingClientStateListener']
    __javacontext__ = 'app'

    @java_method('(Lcom/android/billingclient/api/BillingResult;)V')
    def onBillingSetupFinished(self, billing_result):
        if billing_result.getResponseCode() == 0 and _pending_product_id:
            _query_and_launch(_pending_product_id)

    @java_method('()V')
    def onBillingServiceDisconnected(self):
        pass


class ProductDetailsResponseListener(PythonJavaClass):
    __javainterfaces__ = ['com/android/billingclient/api/ProductDetailsResponseListener']
    __javacontext__ = 'app'

    @java_method('(Lcom/android/billingclient/api/BillingResult;Ljava/util/List;)V')
    def onProductDetailsResponse(self, billing_result, product_details_list):
        if billing_result.getResponseCode() == 0 and product_details_list is not None and product_details_list.size() > 0:
            product_details = product_details_list.get(0)
            p_params = ProductDetailsParams.newBuilder().setProductDetails(product_details).build()
            p_list = ArrayList()
            p_list.add(p_params)

            flow_params = BillingFlowParams.newBuilder().setProductDetailsParamsList(p_list).build()
            activity = PythonActivity.mActivity
            _billing_client.launchBillingFlow(activity, flow_params)


class ConsumeResponseListener(PythonJavaClass):
    __javainterfaces__ = ['com/android/billingclient/api/ConsumeResponseListener']
    __javacontext__ = 'app'

    @java_method('(Lcom/android/billingclient/api/BillingResult;Ljava/lang/String;)V')
    def onConsumeResponse(self, billing_result, purchase_token):
        pass


class AcknowledgePurchaseResponseListener(PythonJavaClass):
    __javainterfaces__ = ['com/android/billingclient/api/AcknowledgePurchaseResponseListener']
    __javacontext__ = 'app'

    @java_method('(Lcom/android/billingclient/api/BillingResult;)V')
    def onAcknowledgePurchaseResponse(self, billing_result):
        pass


def _handle_completed_purchase(purchase):
    global _on_success_callback
    products = purchase.getProducts()
    if products is None or products.size() == 0:
        return
    product_id = products.get(0)
    token = purchase.getPurchaseToken()

    # 1. ยืนยันการรับสินค้ากับ Google Play (ถ้าไม่ยืนยัน Google จะคืนเงินอัตโนมัติใน 3 วัน)
    if product_id.startswith(CONSUMABLE_PREFIXES):
        consume_params = ConsumeParams.newBuilder().setPurchaseToken(token).build()
        _billing_client.consumeAsync(consume_params, ConsumeResponseListener())
    elif not purchase.isAcknowledged():
        ack_params = AcknowledgePurchaseParams.newBuilder().setPurchaseToken(token).build()
        _billing_client.acknowledgePurchase(ack_params, AcknowledgePurchaseResponseListener())

    # 2. ส่งผลลัพธ์กลับไปแจกไอเทมใน shop_system.py
    if callable(_on_success_callback):
        _on_success_callback(product_id)


def _query_and_launch(product_id):
    product = Product.newBuilder().setProductId(product_id).setProductType("inapp").build()
    product_list = ArrayList()
    product_list.add(product)
    params = QueryProductDetailsParams.newBuilder().setProductList(product_list).build()
    _billing_client.queryProductDetailsAsync(params, ProductDetailsResponseListener())


def launch_billing_flow(product_id, on_success_callback):
    global _billing_client, _on_success_callback, _pending_product_id
    _on_success_callback = on_success_callback
    _pending_product_id = product_id

    if _billing_client is None:
        activity = PythonActivity.mActivity
        _billing_client = (
            BillingClient.newBuilder(activity)
            .setListener(PurchasesUpdatedListener())
            .enablePendingPurchases()
            .build()
        )

    if _billing_client.isReady():
        _query_and_launch(product_id)
    else:
        _billing_client.startConnection(BillingClientStateListener())
