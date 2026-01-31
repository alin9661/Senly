import Link from "next/link";

interface AsciiFeatureCardProps {
  href: string;
  icon: string;
  title: string;
  description: string;
  delay?: number;
}

export default function AsciiFeatureCard({
  href,
  icon,
  title,
  description,
  delay = 0,
}: AsciiFeatureCardProps) {
  return (
    <Link
      href={href}
      className="group block animate-fade-in-up"
      style={{ animationDelay: `${delay}ms` }}
    >
      <div
        className="border border-[var(--border-color)] rounded-none bg-[var(--bg-secondary)] p-5 hover:border-[var(--accent-blue)] transition-colors h-full"
        style={{ fontFamily: "var(--font-mono), monospace" }}
      >
        <div className="text-[var(--accent-blue)] text-lg mb-3">{icon}</div>
        <div className="text-[var(--text-primary)] text-sm font-semibold mb-1.5">
          {title}
        </div>
        <div className="text-[var(--text-muted)] text-xs leading-relaxed">
          {description}
        </div>
        <div className="mt-4 text-[var(--accent-blue)] text-xs opacity-0 group-hover:opacity-100 transition-opacity">
          &gt; enter <span className="animate-blink">_</span>
        </div>
      </div>
    </Link>
  );
}
