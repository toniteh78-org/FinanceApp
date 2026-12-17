import re
STUB_HEAD = None

def handler(B, STUB):
    """Тестова мрежа: страницата се зарежда локално (без SRI, защото подменяме Chart.js със заместител); външните адреси се режат."""
    def h(r):
        u = r.request.url
        if u.startswith(B):
            if r.request.resource_type == 'document':
                resp = r.fetch()
                body = resp.text()
                body = re.sub(r'\s+integrity="[^"]*"', '', body)
                body = re.sub(r'\s+crossorigin="[^"]*"', '', body)
                return r.fulfill(response=resp, body=body)
            return r.continue_()
        if 'chart' in u.lower():
            return r.fulfill(body=STUB, content_type='application/javascript')
        return r.abort()
    return h
