from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class LoginRateThrottle(AnonRateThrottle):
    scope = 'login'

class CreateListingRateThrottle(UserRateThrottle):
    scope = 'create_listing'

    def allow_request(self, request, view):
        # نطبق الـ Throttle فقط عند طلب إنشاء إعلان (POST)
        if request.method != 'POST':
            return True
        return super().allow_request(request, view)

class SendMessageRateThrottle(UserRateThrottle):
    scope = 'send_message'

    def allow_request(self, request, view):
        if request.method != 'POST':
            return True
        return super().allow_request(request, view)
