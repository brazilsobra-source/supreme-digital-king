import ErrorBoundary from './components/ErrorBoundary';

import SupremeSlideDashboard from './components/SupremeSlideDashboard';
import { useAppStore } from './store/appStore';

const TopNav = () => {
  // Router-nav এখন ড্যাশবোর্ডের সাথে দরকার নেই (slide footer dots নিয়ন্ত্রণ করে)
  return (
    <div className="w-full flex items-center justify-between px-4 py-3 border-b border-white/10">
      <div className="text-white/90 font-semibold tracking-wide">
        Digital King
        <span className="text-white/40 font-normal"> • Supreme Slide Prototype</span>
      </div>
      <div className="flex gap-3 text-sm text-white/60">
        <span>Use ← / → or touch swipe</span>
      </div>
    </div>
  );
};

function App() {
  // activeSlide এখনো UI তে ব্যবহার করছি না; ভবিষ্যতে স্ক্রল/অ্যানিমেশনে লাগবে।
  useAppStore((s) => s.activeSlide);

  return (
    <ErrorBoundary>
      <div className="min-h-[100svh] bg-[#050611] text-white">
        <TopNav />
        <SupremeSlideDashboard />
      </div>
    </ErrorBoundary>
  );
}

export default App;

