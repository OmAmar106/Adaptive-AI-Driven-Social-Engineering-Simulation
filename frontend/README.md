# AegisPhish AI — Adaptive AI-Powered Social Engineering Simulation & Personalised Defense Platform

> **Final Year Project**  
> An adaptive cybersecurity resilience platform that simulates real-world spear-phishing and vishing attacks, dynamically adjusts attack vectors based on employee behavioral responses, discovers psychological vulnerabilities, and delivers targeted micro-training with measurable outcome validation.

---

## 🌟 Key Innovations & Architecture

Unlike conventional, static phishing simulators that blast identical generic templates to all personnel, **AegisPhish AI** implements a **closed-loop cognitive attacker state machine**:

1. **Adaptive Multi-Turn Attack Loop:**  
   If an employee ignores an initial low-urgency notification (e.g. routine IT certificate renewal), the AI attacker dynamically analyzes the non-response and pivots in real-time — escalating urgency, switching psychological personas (e.g., from IT Helpdesk to Executive CEO / Wire Discretion or Out-of-band Security Alert), or pivoting attack channels to Voice Vishing.

2. **Psychological Vulnerability Fingerprinting:**  
   Profiles 6 core behavioral attack vectors per employee and cluster:
   - *Urgency Bias*
   - *Authority Deference*
   - *Lack of Verification Protocol*
   - *Peer Social Proof*
   - *Greed / Reward Sensitivity*
   - *Fear / Intimidation*

3. **Reinforcement Learning & Continuous Feedback Loop:**  
   Ingests click rates, hesitation times, and audio vishing transcripts to retrain the underlying contextual bandit and transformer models, minimizing organizational breach risk.

4. **Automated Personalized Micro-Training:**  
   Dispatches tailored cognitive debriefs immediately upon failure and re-tests employees to demonstrate measurable behavioral improvement.

---

## 🚀 Features Implemented (11 of 11 Roadmap Capabilities)

| # | Feature Module | Implementation Description |
|---|----------------|----------------------------|
| **1** | **Service Request Portal** | Formal enterprise portal for CISOs to scope, define Rules of Engagement (ROE), select target departments, and legally authorize assessments under NIST SP 800-53 / ISO 27001 guidelines. |
| **2** | **Employee Data Collection** | Enterprise directory capturing names, corporate emails, phone numbers, roles, and department hierarchies with CSV/Active Directory sync and individual risk tier badges. |
| **3** | **Employee Clustering** | Unsupervised 2D behavioral scatter feature space (Authority Deference vs. Urgency Bias) grouping employees into risk cohorts (e.g., *High-Authority Deference*, *Urgency-Susceptible Finance*, *Tech-Overconfident DevOps*). |
| **4** | **ML-Based Analysis** | Multi-armed bandit and Bayesian strategy engine mapping optimal persuasion tactics to employee clusters with real-time parameter tuning levers. |
| **5** | **AI Email Generation Studio** | Generative LLM studio synthesizing context-aware spear-phishing payloads with live Outlook preview, header spoofing analysis, and injected psychological trap callouts. |
| **6** | **Email Tracking & Telemetry** | Real-time millisecond-precision event stream tracking delivery, pixel opens, link clicks, credential entry, and 1-click SOC PhishAlert reports. |
| **7 & 8** | **AI Voice Assessment (Vishing) & Transcripts** | Interactive 2-way telephone social engineering simulator featuring audio speech synthesis, dynamic waveform visualizer, turn-by-turn dialogue options, and deep transcript debriefs with hesitation detection. |
| **9** | **Model Retraining Engine** | Continual learning pipeline displaying training loss convergence curves (NLL), hyperparameter tuning, and an interactive simulated retraining cycle. |
| **10** | **Employee Security Scorecard** | Individual employee profile featuring a custom interactive **Multi-Axis SVG Radar Chart** (6 vulnerability vectors), historical simulation records, and assigned micro-learning modules. |
| **11** | **Analytics & Final Report** | Executive analytics dashboard (detection rate, MTTD, department heatmap) and an exportable/printable **CISO Board-Level Security Audit Report**. |
| **Bonus** | **Live Employee Sandbox** | Dual-perspective mode allowing the user to experience the simulation as an employee in an interactive webmail client, test ignoring the email to watch the AI attacker pivot in real-time, click links to trigger Just-In-Time cognitive debriefs, or report phishing to earn resilience points! |

---

## 🔬 Research Papers & Datasets Integrated

The system is built upon research principles and datasets cited in modern cybersecurity literature:

### Research Papers:
- *Evaluation of a Personalised Phishing Training Based on Users' Phishing Knowledge and Detection Skills*
- *Reinforcing Cybersecurity Hands-on Training With Adaptive Learning*
- *Training Users to Recognize Persuasion Techniques in Vishing Calls*
- *Improving Online Anti-Phishing Training Using Cognitive Large Language Models*
- *Social Engineering and Organisational Dependencies in Phishing Attacks*

### Datasets:
- **Kaggle Phishing Awareness Dataset for Security Breaches**
- **Composite Scam Transcript Dataset** (vishing dialogues, hesitation timestamps)
- **Phishing Urgency, Authority & Persuasion Dataset** (linguistic persuasion levers)
- **HuggingFace Phishing Corpus** (credential harvesting patterns)

---

## 🛠️ Tech Stack

- **Frontend:** React 19 + TypeScript
- **Styling:** Tailwind CSS with custom cyber-security glassmorphism theme
- **Icons:** Lucide React
- **Visualizations:** Custom SVG Radar Charts, Loss History Line Charts, Funnel Progress Bars, and Audio Waveform Visualizers (zero external chart library dependencies, lightweight & blazingly fast)
- **Effects:** Canvas Confetti for gamified security champion achievements
- **Audio:** Web Speech API (`window.speechSynthesis`) for real-time voice vishing

---

## 💻 How to Run Locally

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Start the development server:**
   ```bash
   npm run dev
   ```

3. **Build for production:**
   ```bash
   npm run build
   ```

4. **Preview production build:**
   ```bash
   npm run preview
   ```

---

## 🎓 Final Year Project Evaluation Highlights

When demonstrating this project to reviewers or project evaluators:
1. **Show the Dual-Mode Switcher:** Toggle between the *SOC Command Hub* (Admin/CISO perspective) and *Employee Sandbox* (target employee perspective).
2. **Demonstrate AI Adaptation:** In the *Employee Sandbox*, click **"Ignore / Delete"** on the initial email and show how the AI Attacker immediately logs its reasoning and pivots to Step 2 with higher urgency and a different persona.
3. **Trigger the Voice Vishing Call:** Go to **Features 7 & 8** and click **"Launch Live Interactive Voice Call"** to experience the AI voice bot speaking through the browser with interactive employee response options.
4. **Show the 6-Axis Radar Chart:** Navigate to **Feature 10** to inspect the multi-axis psychological vulnerability fingerprint.
5. **Print the CISO Audit Report:** Navigate to **Feature 11** and toggle to the *CISO Final Audit Document* view.
