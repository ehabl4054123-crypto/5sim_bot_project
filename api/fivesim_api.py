import aiohttp
import time
from core.config import FIVESIM_API_KEY, FIVESIM_BASE_URL, logger

class FiveSimAPI:
    def __init__(self):
        self.base_url = FIVESIM_BASE_URL
        self.headers = {
            "Authorization": f"Bearer {FIVESIM_API_KEY}",
            "Accept": "application/json"
        }
        self._prices_cache = {}
        self._cache_time = 0

    async def _make_request(self, method: str, endpoint: str, **kwargs):
        url = f"{self.base_url}{endpoint}"
        try:
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.request(method, url, **kwargs) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        logger.error(f"❌ خطأ API: {endpoint} | الرد: {error_text}")
                        return None
        except aiohttp.ClientError as e:
            logger.error(f"🌐 مشكلة اتصال: {e}")
            return None

    async def get_prices(self, country: str, product: str):
        response = await self._make_request("GET", "/guest/prices")
        if response and country in response and product in response[country]:
            data = response[country][product]
            for operator, details in data.items():
                if details['count'] > 0:
                    return {"price": details['cost'], "count": details['count'], "operator": operator}
        return None

    async def get_available_countries_with_prices(self, product: str):
        """جلب الدول المتاحة مع أسعارها وكمياتها"""
        if time.time() - self._cache_time > 60 or not self._prices_cache:
            response = await self._make_request("GET", "/guest/prices")
            if response:
                self._prices_cache = response
                self._cache_time = time.time()
        
        if not self._prices_cache:
            return {}
            
        available_data = {}
        for country, products in self._prices_cache.items():
            if product in products:
                for op, data in products[product].items():
                    if data['count'] > 0:
                        # حفظ السعر والكمية للدولة دي
                        available_data[country] = {
                            "price": data['cost'],
                            "count": data['count']
                        }
                        break
        return available_data

    async def buy_number(self, country: str, product: str, operator: str = "any"):
        endpoint = f"/user/buy/activation/{country}/{operator}/{product}"
        response = await self._make_request("GET", endpoint)
        if response and "id" in response:
            return {
                "order_id": response["id"],
                "phone": response["phone"],
                "price": response["price"]
            }
        return None

    async def check_sms(self, order_id: int):
        endpoint = f"/user/check/{order_id}"
        response = await self._make_request("GET", endpoint)
        if response and response.get("status") in ["FINISHED", "RECEIVED"]:
            sms_list = response.get("sms", [])
            if sms_list:
                return sms_list[0].get("code")
        return None

    async def cancel_order(self, order_id: int):
        endpoint = f"/user/cancel/{order_id}"
        return await self._make_request("GET", endpoint)

fivesim = FiveSimAPI()

