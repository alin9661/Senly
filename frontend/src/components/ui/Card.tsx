export default function Card({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={`rounded-xl border border-[var(--border-color)] bg-[var(--bg-secondary)] p-5 ${className}`}
    >
      {children}
    </div>
  );
}
