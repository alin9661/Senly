export const metadata = {
  title: "Terms of Use - Senly",
};

const sections = [
  {
    title: "1. Acceptance of Terms",
    body: `By accessing or using the Senly platform, you agree to be bound by these Terms of Use and all applicable laws and regulations. If you do not agree with any of these terms, you are prohibited from using the platform.`,
  },
  {
    title: "2. Description of Service",
    body: `Senly is a research intelligence platform that provides AI-powered document analysis, entity extraction, relationship mapping, and search capabilities. We reserve the right to modify, suspend, or discontinue any aspect of the service at any time without prior notice.`,
  },
  {
    title: "3. User Accounts",
    body: `You are responsible for maintaining the confidentiality of your account credentials and for all activities that occur under your account. You agree to:

• Provide accurate and complete registration information
• Maintain the security of your password
• Notify us immediately of any unauthorized use of your account
• Accept responsibility for all activities under your account`,
  },
  {
    title: "4. Acceptable Use",
    body: `You agree not to use the platform to:

• Upload content that is unlawful, harmful, or infringes on intellectual property rights
• Attempt to gain unauthorized access to any part of the platform
• Interfere with or disrupt the integrity or performance of the service
• Use automated means to access the service beyond provided APIs
• Reverse engineer or attempt to extract source code from the platform`,
  },
  {
    title: "5. Intellectual Property",
    body: `The Senly platform, including its design, code, features, and documentation, is owned by Senly and protected by intellectual property laws. You retain ownership of any content you upload to the platform.

By uploading content, you grant Senly a limited license to process, analyze, and store that content solely for the purpose of providing the service to you.`,
  },
  {
    title: "6. Data and Privacy",
    body: `Your use of the platform is also governed by our Privacy Policy. By using Senly, you consent to the collection and use of information as described in the Privacy Policy.`,
  },
  {
    title: "7. Limitation of Liability",
    body: `To the maximum extent permitted by law, Senly shall not be liable for any indirect, incidental, special, consequential, or punitive damages resulting from your use of the platform. This includes but is not limited to loss of data, profits, or business opportunities.

The platform is provided "as is" without warranties of any kind, either express or implied.`,
  },
  {
    title: "8. Indemnification",
    body: `You agree to indemnify and hold harmless Senly and its officers, directors, employees, and agents from any claims, damages, or expenses arising from your use of the platform or violation of these terms.`,
  },
  {
    title: "9. Termination",
    body: `We may terminate or suspend your access to the platform at our sole discretion, without prior notice, for conduct that we believe violates these Terms of Use or is harmful to other users or the platform.

Upon termination, your right to use the platform ceases immediately. You may request export of your data within 30 days of termination.`,
  },
  {
    title: "10. Changes to Terms",
    body: `We reserve the right to modify these Terms of Use at any time. We will provide notice of material changes by updating the "Last updated" date on this page. Continued use of the platform after changes constitutes acceptance of the revised terms.`,
  },
  {
    title: "11. Governing Law",
    body: `These Terms of Use shall be governed by and construed in accordance with the laws of the United States, without regard to conflict of law principles.`,
  },
  {
    title: "12. Contact",
    body: `If you have questions about these Terms of Use, please contact us at legal@senly.io.`,
  },
];

export default function TermsOfUsePage() {
  return (
    <div
      className="max-w-3xl mx-auto py-16 px-6"
      style={{ fontFamily: "var(--font-mono), monospace" }}
    >
      <h1
        className="text-2xl font-bold mb-2"
        style={{ color: "var(--text-primary)" }}
      >
        Terms of Use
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
        Please read these Terms of Use carefully before using the Senly
        platform. These terms govern your access to and use of our research
        intelligence services.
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
