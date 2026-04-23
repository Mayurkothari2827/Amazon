import asyncio
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

class Server:
    def __init__(self, server_id: int, capacity: int = 10):
        self.server_id = server_id
        self.capacity = capacity
        self.active_connections = 0

    @property
    def cpu_load(self) -> float:
        return (self.active_connections / self.capacity) * 100 if self.capacity > 0 else 0

    async def handle_request(self, request_id: int, processing_time: float):
        if self.active_connections >= self.capacity:
            logging.warning(f"Server {self.server_id} rejected Request {request_id}. Capacity reached.")
            return False

        self.active_connections += 1

        # Check and alert for CPU load
        current_load = self.cpu_load
        if current_load >= 90: # approaching 100%
            logging.warning(f"ALERT: Server {self.server_id} CPU load is approaching 100% ({current_load:.1f}%)!")

        logging.info(f"Server {self.server_id} started processing Request {request_id}. Active connections: {self.active_connections}/{self.capacity}")

        try:
            # Simulate processing
            await asyncio.sleep(processing_time)
        finally:
            self.active_connections -= 1
            logging.info(f"Server {self.server_id} finished processing Request {request_id}. Active connections: {self.active_connections}/{self.capacity}")

        return True

class LoadBalancer:
    def __init__(self, servers: list[Server]):
        self.servers = servers

    def get_least_connections_server(self) -> Server | None:
        # Filter servers that haven't reached capacity
        available_servers = [s for s in self.servers if s.active_connections < s.capacity]
        if not available_servers:
            return None

        # 'Least Connections' algorithm
        # Find the server with the minimum number of active connections
        return min(available_servers, key=lambda s: s.active_connections)

    async def route_request(self, request_id: int, processing_time: float):
        server = self.get_least_connections_server()
        if server:
            logging.info(f"LoadBalancer routing Request {request_id} to Server {server.server_id}")
            # Delegate request handling to the selected server
            await server.handle_request(request_id, processing_time)
        else:
            logging.error(f"LoadBalancer rejected Request {request_id}. All servers are at full capacity.")

async def main():
    import random

    # Initialize 3 backend servers with a capacity limit (e.g., 20 requests per server)
    servers = [Server(server_id=i, capacity=20) for i in range(1, 4)]

    # Initialize the load balancer
    load_balancer = LoadBalancer(servers)

    # Generate 50 concurrent requests with random processing times
    num_requests = 50
    tasks = []

    for i in range(1, num_requests + 1):
        # Random processing time between 0.1 and 2.0 seconds
        processing_time = random.uniform(0.1, 2.0)

        # Stagger requests slightly to simulate real traffic
        await asyncio.sleep(random.uniform(0.01, 0.05))

        # Schedule the request asynchronously
        task = asyncio.create_task(load_balancer.route_request(request_id=i, processing_time=processing_time))
        tasks.append(task)

    # Wait for all requests to finish
    await asyncio.gather(*tasks)
    logging.info("Simulation completed.")

if __name__ == "__main__":
    asyncio.run(main())
