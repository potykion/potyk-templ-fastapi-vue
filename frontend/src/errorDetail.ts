export function detailFromError(requestError: unknown, fallback: string): string {
  if (!requestError || typeof requestError !== "object" || !("detail" in requestError)) {
    return fallback;
  }
  const detail = requestError.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    const first = detail[0];
    if (first && typeof first === "object" && "msg" in first && typeof first.msg === "string") {
      return first.msg;
    }
  }
  return fallback;
}
