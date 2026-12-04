/** Resolve public asset URLs safely across root ("/") and subpath (e.g. "/sekeripsi/") deploys. */
export function withBaseUrl(rawPath: string | null | undefined): string {
  if (!rawPath) return "";
  if (/^(?:https?:)?\/\//i.test(rawPath) || rawPath.startsWith("data:") || rawPath.startsWith("blob:")) {
    return rawPath;
  }
  const base = import.meta.env.BASE_URL || "/";
  const normalizedBase = base.endsWith("/") ? base : `${base}/`;
  if (rawPath.startsWith(normalizedBase)) {
    return rawPath;
  }
  const cleanPath = rawPath.replace(/^\/+/, "");
  return `${normalizedBase}${cleanPath}`;
}
