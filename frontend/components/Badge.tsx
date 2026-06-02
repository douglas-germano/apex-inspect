export function Badge({ value }: { value?: string | null }) {
  const text = value || "-";
  return <span className={`badge ${text}`}>{text.replaceAll("_", " ")}</span>;
}
