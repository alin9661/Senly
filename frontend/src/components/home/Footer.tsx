"use client";

const columns = [
  {
    title: "Pages",
    links: [
      { label: "About", href: "#about" },
      { label: "Features", href: "#features" },
      { label: "Contact", href: "#contact" },
    ],
  },
  {
    title: "Social",
    links: [
      { label: "X", href: "#" },
      { label: "LinkedIn", href: "#" },
      { label: "Discord", href: "#" },
      { label: "Github", href: "#" },
    ],
  },
  {
    title: "Terms",
    links: [
      { label: "Privacy Policy", href: "/privacy" },
      { label: "Terms of Use", href: "/terms" },
    ],
  },
];

export default function Footer() {
  return (
    <footer
      className="w-full border-t px-6 py-10 mt-12"
      style={{
        fontFamily: "var(--font-mono), monospace",
        borderColor: "var(--border-color)",
      }}
    >
      <div className="max-w-6xl mx-auto flex flex-col gap-8">
        {/* Main row: logo + columns */}
        <div className="flex flex-col md:flex-row justify-between gap-10">
          {/* Logo */}
          <div>
            <span
              className="text-lg font-bold"
              style={{ color: "var(--accent-blue)" }}
            >
              senly
            </span>
          </div>

          {/* Link columns */}
          <div className="flex gap-16">
            {columns.map((col) => (
              <div key={col.title} className="flex flex-col gap-2">
                <span
                  className="text-sm font-semibold mb-1"
                  style={{ color: "var(--text-primary)" }}
                >
                  {col.title}
                </span>
                {col.links.map((link) => (
                  <a
                    key={link.label}
                    href={link.href}
                    className="text-sm transition-colors"
                    style={{ color: "var(--text-muted)" }}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.color = "var(--accent-blue)";
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.color = "var(--text-muted)";
                    }}
                  >
                    {link.label}
                  </a>
                ))}
              </div>
            ))}
          </div>
        </div>

        {/* Copyright */}
        <div
          className="text-xs"
          style={{ color: "var(--text-muted)" }}
        >
          &copy; 2026 Senly
        </div>
      </div>
    </footer>
  );
}
