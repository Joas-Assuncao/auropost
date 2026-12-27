"use client"

import { useReveals } from "@/hooks/useReveals"
import { Nav, Hero, Services, About, Journey } from "@/components/v3/Sections"
import { Operacao } from "@/components/v3/MockupIllos"
import { Quote, WhyChoose, Pricing, Audience } from "@/components/v3/Middle"
import { CtaBanner, Faq, Footer } from "@/components/v3/Closing"

export default function Page() {
  useReveals()
  return (
    <>
      <Nav />
      <main>
        <Hero />
        <Services />
        <Operacao />
        <About />
        <Journey />
        <Quote />
        <WhyChoose />
        <Audience />
        <Pricing />
        <CtaBanner />
        <Faq />
      </main>
      <Footer />
    </>
  )
}
