import Header from "./components/common/Header";
import Footer from "./components/common/Footer";
import UrlDetector from "./components/modules/UrlDetector";
import { ScannerProvider } from "./context/ScannerContext";

export default function App() {
  return (
    <div className="min-h-screen bg-vintage-paper text-ink-black">
      <Header />
      <main className="py-10 md:py-14">
        <ScannerProvider>
          <UrlDetector />
        </ScannerProvider>
      </main>
      <Footer />
    </div>
  );
}
