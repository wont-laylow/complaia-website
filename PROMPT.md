# Complaia Landing Page Refactor
## Assets

The Complaia logo is located at:

`C:\Users\klvna\Desktop\code\complaia_website\app\static\images\image.png`

while the design reference is also located at: `C:\Users\klvna\Desktop\code\complaia_website\app\static\images\design_reference.png`

Locate the logo automatically and replace all existing Osagyefo logos and branding throughout the website.


## Objective

Refactor the existing homepage into a modern, premium enterprise website for **Complaia**.

**Do NOT rewrite the application.**

Reuse the existing FastAPI + Jinja architecture, routing, templates, CSS, and JavaScript wherever practical. Refactor instead of rebuilding, and dont focus to much on the backend at the moment.

The visual direction should closely match the attached landing page reference while using Complaia's branding, logo, and messaging.

---

# Design Reference

The attached mockup is the design inspiration.
located at: `C:\Users\klvna\Desktop\code\complaia_website\app\static\images\design_reference.png`

Replicate its:

- layout
- spacing
- hierarchy
- typography
- card style
- navigation
- button styling
- animations
- section ordering
- overall visual language

Do **not** copy assets directly. Create an original implementation inspired by the design.

---

# Technology Constraints

Keep:

- FastAPI
- Jinja2
- HTML5
- CSS3
- Vanilla JavaScript

Do NOT introduce:

- React
- Vue
- Next.js
- Tailwind
- Bootstrap
- jQuery
- or any complex backend functionality just yet

---

# Branding

Company Name

Complaia

Tagline

Build AI. Build Trust. Build the Future.

Mission

Helping organizations adopt AI responsibly through governance, compliance, education, and secure AI infrastructure.

---

# Logo

The official logo is located in:

app/static/images/

Replace every Osagyefo logo with the Complaia logo.

Use it in:

- Navbar
- Footer
- Favicon
- Social preview

---

# Color Palette

Primary
#0F172A

Secondary
#2563EB

Accent
#5F8F5A

Background
#FFFFFF

Surface
#F8FAFC

Border
#E2E8F0

Text
#0F172A

Muted
#64748B

---

# Design Principles

The website should feel like a modern enterprise software company.

Keywords:

- trustworthy
- premium
- spacious
- secure
- intelligent
- minimal
- elegant

Use:

- generous whitespace
- rounded cards
- subtle shadows
- soft gradients
- smooth animations
- clean typography
- consistent spacing
- responsive layout

Avoid:

- clutter
- oversized icons
- bright colors
- heavy gradients
- unnecessary animations

---

# Navigation

Navbar should contain:

Home

Services

Products

Academy

Resources

About

Contact

Primary CTA

Take Our AI Readiness Assessment

Navbar should become sticky after scrolling.

---

# Hero Section

Large left-aligned headline.

Headline

Build AI.
Build Trust.
Build the Future.

Supporting copy:

Explain that Complaia helps organizations adopt AI safely through governance, compliance, education, private AI deployments, and strategic consulting.

Buttons

Primary

Take Our AI Readiness Assessment

Secondary

Explore Services

Right side:

Use the Complaia logo as the hero visual with subtle animated background graphics.

---

# Trusted By

Placeholder logos for future clients.

Keep this section minimal.

---

# Services Section

Five premium cards.

Services

- AI Governance
- AI Compliance
- Private AI Infrastructure
- AI Training & Workshops
- AI Strategy Consulting

Each card should contain:

- icon
- title
- short description

Hover effects should be subtle.

---

# Why Complaia

Dark background section.

Explain the company's value proposition.

Highlight:

- Reduce AI Risks
- Protect Sensitive Data
- Improve AI Literacy
- Accelerate Responsible AI Adoption

Each benefit should have:

- icon
- title
- description

---

# Products

Feature:

Complaia Redact

Describe it as:

"Automatically detect and remove sensitive information before using AI tools."

Other products:

- Complaia Academy
- Complaia Guard
- Private AI Platform

---

# Free Tools

Create a dedicated section titled:

Free AI Tools

Include cards for:

- Complaia Redact
- AI Readiness Assessment
- AI Policy Generator
- AI Risk Assessment
- Prompt Security Checker

Each card should contain:

- title
- short description
- Learn More button

---

# AI Readiness Assessment CTA

Large featured section.

Include:

sample readiness score

progress bars

assessment preview

CTA button

Take Our AI Readiness Assessment

The assessment page can initially be a placeholder.

---

# Footer

Include:

Company

Services

Resources

Products

Contact

Social Links

Copyright

Privacy Policy

Terms

---

# Animations

Use lightweight animations.

Examples:

- fade in
- slide up
- hover elevation
- smooth scrolling

Animations should never distract from content.

---

# Accessibility

Maintain semantic HTML.

Keyboard navigation.

Proper heading hierarchy.

Alt text.

Accessible color contrast.

---

# Performance

Optimize images.

Avoid unnecessary JavaScript.

Lazy-load non-critical assets.

Keep CSS modular.

---

# Code Quality

Before making changes:

- Analyze the existing project.
- Reuse components whenever possible.
- Preserve existing routing.

After each major change:

- Verify templates render correctly.
- Verify responsiveness.
- Remove duplicate code.
- Fix invalid HTML.
- Ensure the project still runs.

Do not sacrifice maintainability for visual appearance.