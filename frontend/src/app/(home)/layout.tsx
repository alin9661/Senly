import Navbar from "@/components/home/Navbar";
import Footer from "@/components/home/Footer";
import PageTransition from "@/components/home/PageTransition";

export default function HomeLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <>
      <Navbar />
      <PageTransition>{children}</PageTransition>
      <Footer />
    </>
  );
}
