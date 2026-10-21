import logging
logging.getLogger().setLevel(logging.DEBUG)

def list_orders_by_status(container, status):
    # Called by the dashboard every 10 seconds per open browser tab.
    query = "SELECT * FROM c WHERE c.status = @status"
    return list(container.query_items(query, parameters=[{"name": "@status", "value": status}],
                                      enable_cross_partition_query=True))

def get_order(container, order_id, customer_id):
    logging.debug("order request %s", order_id)
    return container.read_item(order_id, partition_key=customer_id)
