export default function Spinner({ size = "md" }: { size?: "sm" | "md" | "lg" }) {
  const sizeClasses = {
    sm: "w-4 h-4",
    md: "w-6 h-6",
    lg: "w-10 h-10",
  };

  return (
    <div
      className={`${sizeClasses[size]} border-2 border-[var(--border-color)] border-t-blue-500 rounded-full animate-spin`}
    />
  );
}
