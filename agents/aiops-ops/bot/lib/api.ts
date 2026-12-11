export function apiBaseUrl(): string {
  return (
    process.env.AIOPS_API_BASE_URL?.replace(/\/$/, "") ||
    "http://127.0.0.1:8080"
  );
}

export async function apiGet(path: string): Promise<{
  status: number;
  body: unknown;
}> {
  const response = await fetch(`${apiBaseUrl()}${path}`);
  const text = await response.text();
  let body: unknown = text;
  try {
    body = JSON.parse(text);
  } catch {
    // keep text
  }
  return { status: response.status, body };
}

export async function apiPostJson(
  path: string,
  payload: Record<string, unknown>,
): Promise<{ status: number; body: unknown }> {
  const response = await fetch(`${apiBaseUrl()}${path}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload),
  });
  const text = await response.text();
  let body: unknown = text;
  try {
    body = JSON.parse(text);
  } catch {
    // keep text
  }
  return { status: response.status, body };
}
