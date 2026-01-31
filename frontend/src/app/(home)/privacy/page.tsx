export const metadata = {
  title: "Privacy Policy - Senly",
};

const sections = [
  {
    title: "1. Information We Collect",
    body: `We collect information you provide directly when you create an account, upload documents, or contact us. This includes your name, email address, and any content you submit to the platform.

We also automatically collect usage data such as your IP address, browser type, pages visited, and interactions with the platform. This helps us improve our services and maintain security.`,
  },
  {
    title: "2. How We Use Your Information",
    body: `We use the information we collect to:

• Provide, maintain, and improve the Senly platform
• Process and analyze documents you upload
• Send you technical notices and support messages
• Respond to your comments and questions
• Monitor and analyze usage trends to improve user experience
• Detect, investigate, and prevent fraudulent or unauthorized activity`,
  },
  {
    title: "3. Data Storage and Security",
    body: `Your data is stored on secure servers with industry-standard encryption at rest and in transit. We implement appropriate technical and organizational measures to protect your personal information against unauthorized access, alteration, disclosure, or destruction.

Document content processed through our AI systems is not used to train models or shared with third parties unless explicitly authorized by you.`,
  },
  {
    title: "4. Cookies and Tracking",
    body: `We use essential cookies to maintain your session and preferences. We may also use analytics cookies to understand how you interact with our platform. You can control cookie preferences through your browser settings.`,
  },
  {
    title: "5. Third-Party Services",
    body: `We may share limited information with third-party service providers who assist in operating our platform, such as cloud hosting and analytics services. These providers are contractually obligated to protect your data and use it only for the purposes we specify.

We do not sell your personal information to third parties.`,
  },
  {
    title: "6. Data Retention",
    body: `We retain your personal information for as long as your account is active or as needed to provide you services. You may request deletion of your account and associated data at any time by contacting us.`,
  },
  {
    title: "7. Your Rights",
    body: `Depending on your jurisdiction, you may have the right to:

• Access the personal information we hold about you
• Request correction of inaccurate data
• Request deletion of your data
• Object to or restrict processing of your data
• Export your data in a portable format

To exercise any of these rights, please contact us at privacy@senly.io.`,
  },
  {
    title: "8. Changes to This Policy",
    body: `We may update this Privacy Policy from time to time. We will notify you of any material changes by posting the new policy on this page and updating the "Last updated" date.`,
  },
  {
    title: "9. Contact Us",
    body: `If you have questions about this Privacy Policy, please contact us at privacy@senly.io.`,
  },
];

export default function PrivacyPolicyPage() {
  return (
    <div
      className="max-w-3xl mx-auto py-16 px-6"
      style={{ fontFamily: "var(--font-mono), monospace" }}
    >
      <h1
        className="text-2xl font-bold mb-2"
        style={{ color: "var(--text-primary)" }}
      >
        Privacy Policy
      </h1>
      <p
        className="text-sm mb-10"
        style={{ color: "var(--text-muted)" }}
      >
        Last updated: January 31, 2026
      </p>

      <p
        className="text-sm leading-relaxed mb-10"
        style={{ color: "var(--text-secondary)" }}
      >
        At Senly, we take your privacy seriously. This Privacy Policy explains
        how we collect, use, disclose, and safeguard your information when you
        use our research intelligence platform.
      </p>

      <div className="flex flex-col gap-8">
        {sections.map((section) => (
          <div key={section.title}>
            <h2
              className="text-base font-semibold mb-3"
              style={{ color: "var(--text-primary)" }}
            >
              {section.title}
            </h2>
            <p
              className="text-sm leading-relaxed whitespace-pre-line"
              style={{ color: "var(--text-secondary)" }}
            >
              {section.body}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
