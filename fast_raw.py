import orjson
from starlette.responses import Response


# async def fast_raw_view(request):
#     return Response(orjson.dumps({"status": "ok"}), media_type="application/json")

async def fast_raw_view(request):
    from apps.account.models import Account
    data = {}
    # try:
    #     obj = await Account.objects.acount()
    #     data = {"id": obj}
    # except:
    #     data = {"error": "Not found"}
    print(data)
    return Response(orjson.dumps(data), media_type="application/json")