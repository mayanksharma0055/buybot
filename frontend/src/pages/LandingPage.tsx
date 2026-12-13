import { Hero } from "@/components/landing/Hero";
import { PlatformTicker } from "@/components/landing/PlatformTicker";
import { FeatureGrid } from "@/components/landing/FeatureGrid";
import { CTASection } from "@/components/landing/CTASection";

export default function LandingPage() {
  return (
    <div>
      <Hero />
      <PlatformTicker />
      <FeatureGrid />
      <CTASection />
    </div>
  );
}
