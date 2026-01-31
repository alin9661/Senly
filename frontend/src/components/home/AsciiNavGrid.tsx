import AsciiFeatureCard from "./AsciiFeatureCard";

const features = [
  {
    href: "/search",
    icon: "[>_]",
    title: "Search",
    description: "AI-powered semantic search across all documents and entities",
  },
  {
    href: "/documents",
    icon: "{doc}",
    title: "Documents",
    description: "Upload, process, and browse your research documents",
  },
  {
    href: "/entities",
    icon: "<@>",
    title: "Entities",
    description: "Explore extracted companies, people, sectors, and concepts",
  },
  {
    href: "/graph",
    icon: "(o)-(o)",
    title: "Graph Explorer",
    description: "Visualize relationships between entities in your knowledge graph",
  },
  {
    href: "/dashboard",
    icon: "[|||]",
    title: "Dashboard",
    description: "System metrics, data quality, and freshness overview",
  },
];

export default function AsciiNavGrid() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
      {features.map((f, i) => (
        <AsciiFeatureCard key={f.href} {...f} delay={i * 100} />
      ))}
    </div>
  );
}
