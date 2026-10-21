import logging, os
logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))

def handle(request):
    logging.debug("payload %s", request.get_json())  # full event payload incl. customer email
    ...
