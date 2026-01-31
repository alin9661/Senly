"use client";

export default function Navbar() {
  return (
    <nav
      className="sticky top-0 z-50 w-full border-b px-6 py-3 flex items-center"
      style={{
        fontFamily: "var(--font-mono), monospace",
        backgroundColor: "var(--bg-primary)",
        borderColor: "var(--border-color)",
      }}
    >
      {/* Left: Brand */}
      <div className="flex-1">
        <span
          className="text-lg font-bold"
          style={{ color: "var(--accent-blue)" }}
        >
          senly
        </span>
      </div>

      {/* Center: Nav Links */}
      <div className="flex-1 flex justify-center gap-6">
        {["About", "Features", "Contact"].map((item) => (
          <a
            key={item}
            href={`#${item.toLowerCase()}`}
            className="text-sm transition-colors"
            style={{ color: "var(--text-secondary)" }}
            onMouseEnter={(e) => {
              e.currentTarget.style.color = "var(--accent-blue)";
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.color = "var(--text-secondary)";
            }}
          >
            {item}
          </a>
        ))}
      </div>

      {/* Right: Log in */}
      <div className="flex-1 flex justify-end">
        <button
          className="px-4 py-1.5 rounded-lg text-sm border transition-colors cursor-pointer"
          style={{
            borderColor: "var(--border-color)",
            color: "var(--text-primary)",
            backgroundColor: "transparent",
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.borderColor = "var(--accent-blue)";
            e.currentTarget.style.color = "var(--accent-blue)";
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.borderColor = "var(--border-color)";
            e.currentTarget.style.color = "var(--text-primary)";
          }}
        >
          log in
        </button>
      </div>
    </nav>
  );
}
