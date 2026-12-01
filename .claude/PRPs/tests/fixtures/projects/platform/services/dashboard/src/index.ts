export async function loadOrders(apiUrl: string): Promise<{ id: string; total: number }[]> {
  const response = await fetch(`${apiUrl}/orders`);
  return response.json();
}
