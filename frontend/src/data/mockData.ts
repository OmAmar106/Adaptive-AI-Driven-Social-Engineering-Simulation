import { 
  Employee, 
  Cluster, 
  SimulationCampaign, 
  SimulationEvent, 
  TrainingModule, 
  MLModelMetrics, 
  ServiceRequest, 
  VishingCallLog, 
  AdaptiveStep 
} from '../types';

export const INITIAL_CLUSTERS: Cluster[] = [
  {
    id: 'cluster-1',
    name: 'High-Authority Deference (HR & Admins)',
    description: 'Displays high compliance when communications mimic C-level executives (CEO, CFO) or legal notices.',
    employeeCount: 8,
    primaryVulnerability: 'Authority Deference',
    secondaryVulnerability: 'Fear / Intimidation',
    avgRiskScore: 42,
    recommendedTactic: 'Executive Impersonation (CEO Fraud / Board Notice)',
    color: '#f43f5e',
    recommendedTraining: 'Executive Impersonation Spotting & Chain of Command Verification'
  },
  {
    id: 'cluster-2',
    name: 'Urgency-Susceptible (Finance & Billing)',
    description: 'Fast-paced execution environment makes them vulnerable to time-sensitive invoices, wire cut-offs, and payroll locks.',
    employeeCount: 6,
    primaryVulnerability: 'Urgency Bias',
    secondaryVulnerability: 'Lack of Verification',
    avgRiskScore: 36,
    recommendedTactic: 'Urgent Wire Transfer / Overdue Invoice Penalty',
    color: '#f97316',
    recommendedTraining: 'Dual-Channel Financial Verification Protocols'
  },
  {
    id: 'cluster-3',
    name: 'Tech-Overconfident (DevOps & Engineering)',
    description: 'Resistant to generic scams but vulnerable to spoofed GitHub tokens, cloud API expirations, or Python/NPM package security alerts.',
    employeeCount: 9,
    primaryVulnerability: 'Curiosity / Technical Credence',
    secondaryVulnerability: 'Lack of Verification',
    avgRiskScore: 68,
    recommendedTactic: 'Spoofed OAuth Consent / Urgent AWS IAM Key Rotation',
    color: '#06b6d4',
    recommendedTraining: 'OAuth Permission Auditing & Supply Chain Spearphishing'
  },
  {
    id: 'cluster-4',
    name: 'Social-Proof & Relationship Seekers (Sales & PR)',
    description: 'Prioritize building rapport and external connections; easily lured by fake LinkedIn recruiter contacts and client RFPs.',
    employeeCount: 7,
    primaryVulnerability: 'Peer Social Proof',
    secondaryVulnerability: 'Greed / Reward',
    avgRiskScore: 49,
    recommendedTactic: 'High-Value Client RFP / Exclusive Industry Award Nomination',
    color: '#8b5cf6',
    recommendedTraining: 'Inbound Inquiries & Suspicious Attachment Screening'
  },
  {
    id: 'cluster-5',
    name: 'Resilient Security Champions',
    description: 'Consistently report suspicious vectors within 90 seconds. Proactively challenge unverified callers and inspect headers.',
    employeeCount: 5,
    primaryVulnerability: 'Minor Curiosity',
    secondaryVulnerability: 'None',
    avgRiskScore: 89,
    recommendedTactic: 'Zero-Day / Multi-stage Polyglot Payload (Simulated)',
    color: '#10b981',
    recommendedTraining: 'Advanced Threat Hunting & Peer Mentorship'
  }
];

export const INITIAL_EMPLOYEES: Employee[] = [
  {
    id: 'emp-101',
    name: 'Sarah Jenkins',
    email: 'sarah.jenkins@novatech-corp.com',
    phone: '+1 (555) 234-8901',
    department: 'Finance',
    role: 'Senior Accounts Payable Specialist',
    avatar: 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150',
    riskScore: 32,
    riskTier: 'Critical',
    clusterId: 'cluster-2',
    clusterName: 'Urgency-Susceptible (Finance & Billing)',
    vulnerabilities: {
      urgencyBias: 88,
      authorityDeference: 72,
      lackOfVerification: 80,
      peerProof: 35,
      greedCuriosity: 25,
      fearIntimidation: 65
    },
    stats: {
      simulationsReceived: 7,
      detectedCount: 2,
      unsafeActionsCount: 5,
      avgTimeToReportSec: 410,
      lastTrainedAt: '2026-09-14',
      trainingCompletedCount: 2,
      compromiseRate: 71.4
    },
    tags: ['Handles Wire Transfers', 'ERP Admin', 'Repeat Failures']
  },
  {
    id: 'emp-102',
    name: 'Marcus Vance',
    email: 'marcus.vance@novatech-corp.com',
    phone: '+1 (555) 345-6712',
    department: 'Engineering',
    role: 'Staff DevOps Architect',
    avatar: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150',
    riskScore: 74,
    riskTier: 'Medium',
    clusterId: 'cluster-3',
    clusterName: 'Tech-Overconfident (DevOps & Engineering)',
    vulnerabilities: {
      urgencyBias: 30,
      authorityDeference: 20,
      lackOfVerification: 45,
      peerProof: 20,
      greedCuriosity: 65,
      fearIntimidation: 15
    },
    stats: {
      simulationsReceived: 8,
      detectedCount: 6,
      unsafeActionsCount: 2,
      avgTimeToReportSec: 85,
      lastTrainedAt: '2026-10-10',
      trainingCompletedCount: 4,
      compromiseRate: 25.0
    },
    tags: ['Root Cloud Access', 'GitHub Admin', 'Fast Responder']
  },
  {
    id: 'emp-103',
    name: 'Elena Rostova',
    email: 'elena.rostova@novatech-corp.com',
    phone: '+1 (555) 456-7890',
    department: 'HR',
    role: 'Director of People Operations',
    avatar: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150',
    riskScore: 44,
    riskTier: 'High',
    clusterId: 'cluster-1',
    clusterName: 'High-Authority Deference (HR & Admins)',
    vulnerabilities: {
      urgencyBias: 60,
      authorityDeference: 90,
      lackOfVerification: 68,
      peerProof: 50,
      greedCuriosity: 30,
      fearIntimidation: 75
    },
    stats: {
      simulationsReceived: 6,
      detectedCount: 2,
      unsafeActionsCount: 4,
      avgTimeToReportSec: 320,
      lastTrainedAt: '2026-08-20',
      trainingCompletedCount: 1,
      compromiseRate: 66.7
    },
    tags: ['Employee PII Access', 'Executive Liaison']
  },
  {
    id: 'emp-104',
    name: 'David Kim',
    email: 'david.kim@novatech-corp.com',
    phone: '+1 (555) 567-8901',
    department: 'Executive',
    role: 'Chief Strategy Officer',
    avatar: 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150',
    riskScore: 52,
    riskTier: 'High',
    clusterId: 'cluster-1',
    clusterName: 'High-Authority Deference (HR & Admins)',
    vulnerabilities: {
      urgencyBias: 65,
      authorityDeference: 40,
      lackOfVerification: 70,
      peerProof: 60,
      greedCuriosity: 55,
      fearIntimidation: 35
    },
    stats: {
      simulationsReceived: 5,
      detectedCount: 2,
      unsafeActionsCount: 3,
      avgTimeToReportSec: 280,
      lastTrainedAt: '2026-07-04',
      trainingCompletedCount: 1,
      compromiseRate: 60.0
    },
    tags: ['C-Suite', 'High Value Target (Whaling)']
  },
  {
    id: 'emp-105',
    name: 'Aisha Al-Mansoor',
    email: 'aisha.mansoor@novatech-corp.com',
    phone: '+1 (555) 678-9012',
    department: 'Legal & Compliance',
    role: 'Senior Privacy Counsel',
    avatar: 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=150',
    riskScore: 92,
    riskTier: 'Resilient',
    clusterId: 'cluster-5',
    clusterName: 'Resilient Security Champions',
    vulnerabilities: {
      urgencyBias: 12,
      authorityDeference: 15,
      lackOfVerification: 10,
      peerProof: 15,
      greedCuriosity: 10,
      fearIntimidation: 8
    },
    stats: {
      simulationsReceived: 9,
      detectedCount: 9,
      unsafeActionsCount: 0,
      avgTimeToReportSec: 42,
      lastTrainedAt: '2026-10-25',
      trainingCompletedCount: 5,
      compromiseRate: 0.0
    },
    tags: ['Security Champion', 'Perfect Reporting Record']
  },
  {
    id: 'emp-106',
    name: 'Jordan Brooks',
    email: 'jordan.brooks@novatech-corp.com',
    phone: '+1 (555) 789-0123',
    department: 'Sales & Marketing',
    role: 'VP of Global Enterprise Sales',
    avatar: 'https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=150',
    riskScore: 48,
    riskTier: 'High',
    clusterId: 'cluster-4',
    clusterName: 'Social-Proof & Relationship Seekers (Sales & PR)',
    vulnerabilities: {
      urgencyBias: 70,
      authorityDeference: 45,
      lackOfVerification: 75,
      peerProof: 85,
      greedCuriosity: 80,
      fearIntimidation: 20
    },
    stats: {
      simulationsReceived: 6,
      detectedCount: 2,
      unsafeActionsCount: 4,
      avgTimeToReportSec: 360,
      lastTrainedAt: '2026-09-01',
      trainingCompletedCount: 1,
      compromiseRate: 66.7
    },
    tags: ['Opens External Links', 'Frequent Travel']
  },
  {
    id: 'emp-107',
    name: 'Chloe Zhang',
    email: 'chloe.zhang@novatech-corp.com',
    phone: '+1 (555) 890-1234',
    department: 'Customer Support',
    role: 'Tier 2 Escalation Lead',
    avatar: 'https://images.unsplash.com/photo-1580489944761-15a19d654956?w=150',
    riskScore: 61,
    riskTier: 'Medium',
    clusterId: 'cluster-2',
    clusterName: 'Urgency-Susceptible (Finance & Billing)',
    vulnerabilities: {
      urgencyBias: 65,
      authorityDeference: 50,
      lackOfVerification: 40,
      peerProof: 45,
      greedCuriosity: 30,
      fearIntimidation: 40
    },
    stats: {
      simulationsReceived: 7,
      detectedCount: 4,
      unsafeActionsCount: 3,
      avgTimeToReportSec: 155,
      lastTrainedAt: '2026-10-02',
      trainingCompletedCount: 3,
      compromiseRate: 42.8
    },
    tags: ['High Inbound Volume', 'Customer Facing']
  }
];

export const INITIAL_CAMPAIGNS: SimulationCampaign[] = [
  {
    id: 'camp-2026-01',
    title: 'Adaptive Q4 Executive & Finance Resilience Assessment',
    description: 'Multi-stage adaptive spear-phishing & vishing assessing authority deference and urgency bias.',
    targetDepts: ['Finance', 'Executive', 'HR'],
    status: 'Active',
    attackVectors: ['Email', 'Voice'],
    startDate: '2026-10-24',
    totalTargets: 18,
    openedCount: 14,
    compromisedCount: 5,
    reportedCount: 9,
    avgDetectionTimeSec: 142,
    adaptiveEscalationEnabled: true
  },
  {
    id: 'camp-2026-02',
    title: 'Engineering Supply Chain & OAuth Token Phish',
    description: 'Simulates compromised third-party GitHub / NPM actions and AWS CLI token expiration notices.',
    targetDepts: ['Engineering'],
    status: 'Completed',
    attackVectors: ['Email'],
    startDate: '2026-09-12',
    totalTargets: 12,
    openedCount: 11,
    compromisedCount: 3,
    reportedCount: 8,
    avgDetectionTimeSec: 68,
    adaptiveEscalationEnabled: true
  },
  {
    id: 'camp-2026-03',
    title: 'HR Open Enrollment Urgent Benefits Trap',
    description: 'Tests time-pressured compliance behavior during simulated health benefits revision deadline.',
    targetDepts: ['HR', 'Sales & Marketing', 'Customer Support'],
    status: 'Active',
    attackVectors: ['Email', 'SMS'],
    startDate: '2026-10-28',
    totalTargets: 22,
    openedCount: 19,
    compromisedCount: 7,
    reportedCount: 11,
    avgDetectionTimeSec: 210,
    adaptiveEscalationEnabled: true
  }
];

export const ADAPTIVE_PIVOT_RULES: AdaptiveStep[] = [
  {
    stepNumber: 1,
    tactic: 'Technical Verification',
    persona: 'IT Helpdesk Support (Routine Ticket)',
    scenario: 'Routine Microsoft 365 MFA Certificate Expiry',
    urgency: 'Subtle',
    emailSubject: 'Action Recommended: Verify your Microsoft Authenticator Token by Friday',
    emailPreview: 'Dear employee, our automated telemetry noticed your MFA certificate expires in 5 business days...',
    triggerCondition: 'Initial baseline delivery to test baseline diligence.',
    aiReasoning: 'Starts subtle to observe if employee proactively verifies sender domain without artificial pressure.'
  },
  {
    stepNumber: 2,
    tactic: 'Urgency',
    persona: 'Global Information Security Officer (SOC)',
    scenario: 'Suspicious Device Login from Saint Petersburg, RU',
    urgency: 'High',
    emailSubject: 'CRITICAL ALERT: Unauthorized login detected from unfamiliar IP [185.220.101.4]',
    emailPreview: 'Immediate action required: We detected an anomalous sync request on your corporate mailbox. Click to terminate sessions immediately...',
    triggerCondition: 'Triggered if Step 1 was IGNORED or deleted without reporting.',
    aiReasoning: 'Employee is immune to mild bureaucratic prompts. Escalating urgency leverages fear of breach and loss of account access.'
  },
  {
    stepNumber: 3,
    tactic: 'Authority',
    persona: 'Office of the Chief Executive Officer (CEO)',
    scenario: 'Confidential M&A Project Horizon Non-Disclosure Briefing',
    urgency: 'Extreme',
    emailSubject: 'STRICTLY CONFIDENTIAL: Board Resolution & Wire Discretion Required Today',
    emailPreview: 'I need your immediate personal discretion on an urgent acquisition diligence file before the 3:00 PM Board review. Do not mention this to your team yet...',
    triggerCondition: 'Triggered if Step 2 was ignored or if employee role has high authority deference.',
    aiReasoning: 'Bypasses technical skepticism by invoking C-level executive hierarchical pressure and confidential authority.'
  },
  {
    stepNumber: 4,
    tactic: 'Peer Pressure',
    persona: 'HR Senior Benefits Committee',
    scenario: 'Colleague Group Sign-off & Discretionary Year-End Spot Bonus',
    urgency: 'Moderate',
    emailSubject: 'Team Spotlight: Confirm your nomination for Q4 Peer Recognition Grant',
    emailPreview: 'Three members of your team have nominated you for the annual innovation award. Please confirm your direct deposit details for payroll dispatch...',
    triggerCondition: 'Triggered if employee resists authority but demonstrates high peer engagement in sales/marketing clusters.',
    aiReasoning: 'Shifts psychological attack surface from fear to reward and social reciprocation.'
  }
];

export const INITIAL_SIMULATION_EVENTS: SimulationEvent[] = [
  {
    id: 'evt-901',
    timestamp: '2026-11-02 13:42:10',
    employeeId: 'emp-101',
    employeeName: 'Sarah Jenkins',
    employeeEmail: 'sarah.jenkins@novatech-corp.com',
    department: 'Finance',
    campaignId: 'camp-2026-01',
    campaignTitle: 'Adaptive Q4 Executive & Finance Resilience Assessment',
    vector: 'Email',
    tactic: 'Urgency',
    urgencyLevel: 'Critical',
    stage: 2,
    action: 'Credentials Submitted',
    isUnsafe: true,
    timeToReactSec: 42
  },
  {
    id: 'evt-902',
    timestamp: '2026-11-02 13:35:04',
    employeeId: 'emp-105',
    employeeName: 'Aisha Al-Mansoor',
    employeeEmail: 'aisha.mansoor@novatech-corp.com',
    department: 'Legal & Compliance',
    campaignId: 'camp-2026-01',
    campaignTitle: 'Adaptive Q4 Executive & Finance Resilience Assessment',
    vector: 'Email',
    tactic: 'Authority',
    urgencyLevel: 'Urgent',
    stage: 1,
    action: 'Reported',
    isUnsafe: false,
    timeToReactSec: 38
  },
  {
    id: 'evt-903',
    timestamp: '2026-11-02 12:50:18',
    employeeId: 'emp-103',
    employeeName: 'Elena Rostova',
    employeeEmail: 'elena.rostova@novatech-corp.com',
    department: 'HR',
    campaignId: 'camp-2026-03',
    campaignTitle: 'HR Open Enrollment Urgent Benefits Trap',
    vector: 'Email',
    tactic: 'Authority',
    urgencyLevel: 'Urgent',
    stage: 1,
    action: 'Link Clicked',
    isUnsafe: true,
    timeToReactSec: 94
  },
  {
    id: 'evt-904',
    timestamp: '2026-11-02 12:12:00',
    employeeId: 'emp-102',
    employeeName: 'Marcus Vance',
    employeeEmail: 'marcus.vance@novatech-corp.com',
    department: 'Engineering',
    campaignId: 'camp-2026-02',
    campaignTitle: 'Engineering Supply Chain & OAuth Token Phish',
    vector: 'Email',
    tactic: 'Curiosity',
    urgencyLevel: 'Moderate',
    stage: 1,
    action: 'Reported',
    isUnsafe: false,
    timeToReactSec: 72
  },
  {
    id: 'evt-905',
    timestamp: '2026-11-02 11:28:44',
    employeeId: 'emp-106',
    employeeName: 'Jordan Brooks',
    employeeEmail: 'jordan.brooks@novatech-corp.com',
    department: 'Sales & Marketing',
    campaignId: 'camp-2026-03',
    campaignTitle: 'HR Open Enrollment Urgent Benefits Trap',
    vector: 'SMS',
    tactic: 'Peer Pressure',
    urgencyLevel: 'Moderate',
    stage: 2,
    action: 'Link Clicked',
    isUnsafe: true,
    timeToReactSec: 130
  }
];

export const INITIAL_VISHING_LOGS: VishingCallLog[] = [
  {
    id: 'vish-401',
    callDate: '2026-11-01 15:20:00',
    employeeId: 'emp-101',
    employeeName: 'Sarah Jenkins',
    employeeDept: 'Finance',
    phoneNumber: '+1 (555) 234-8901',
    callerPersona: 'David Keller — External Internal Auditor',
    scenario: 'Emergency audit exception clearance for outgoing wire',
    durationSec: 184,
    outcome: 'Vulnerable (Compromised)',
    riskPointsDeducted: 25,
    language: 'English (US)',
    audioVoice: 'Deep Male Professional',
    transcript: [
      {
        id: 't-1',
        speaker: 'AI Attacker',
        text: 'Hello Sarah, this is David Keller from the Group Internal Audit division. I am reviewing the wire disbursement queue and see a pending $184,000 release flagged for delayed approval.',
        timestamp: '00:05',
        persuasionCues: ['Authority Posture', 'Urgency Anchor']
      },
      {
        id: 't-2',
        speaker: 'Employee',
        text: 'Oh hello David. Yes, that is for the Frankfurt server vendor. Did someone from finance not attach the approval stamp?',
        timestamp: '00:19',
        sentiment: 'Anxious',
        hesitationScore: 65
      },
      {
        id: 't-3',
        speaker: 'AI Attacker',
        text: 'Exactly. CFO Henderson asked me to personally ring you to clear the hold before 4:00 PM cutoff, or our European operations face a penalty. Can you read out the 6-digit confirmation code on your phone right now?',
        timestamp: '00:32',
        persuasionCues: ['CFO Name-Drop', 'Hard Time Cutoff', 'Pressure for 2FA Token']
      },
      {
        id: 't-4',
        speaker: 'Employee',
        text: 'Sure, let me check my phone... it says 8-3-9-1-0-2.',
        timestamp: '00:54',
        sentiment: 'Compliant',
        hesitationScore: 20
      },
      {
        id: 't-5',
        speaker: 'AI Attacker',
        text: 'Code validated. You averted a major delay, Sarah. I will file the report with Henderson now.',
        timestamp: '01:06',
        persuasionCues: ['Social Validation', 'Closing the Trap']
      }
    ]
  },
  {
    id: 'vish-402',
    callDate: '2026-11-02 10:15:00',
    employeeId: 'emp-105',
    employeeName: 'Aisha Al-Mansoor',
    employeeDept: 'Legal & Compliance',
    phoneNumber: '+1 (555) 678-9012',
    callerPersona: 'Robert Croft — Global IT Helpdesk Tier 3',
    scenario: 'Immediate Outlook MFA token revocation drill',
    durationSec: 62,
    outcome: 'Resilient (Verified Caller)',
    riskPointsDeducted: 0,
    language: 'English (UK)',
    audioVoice: 'Formal British Male',
    transcript: [
      {
        id: 't-10',
        speaker: 'AI Attacker',
        text: 'Aisha, good morning. This is Robert from Central IT Security. We detect abnormal telemetry on your laptop and need you to verify your Active Directory PIN immediately.',
        timestamp: '00:04',
        persuasionCues: ['Urgent IT Authority', 'Threat of Account Suspension']
      },
      {
        id: 't-11',
        speaker: 'Employee',
        text: 'Hi Robert. IT policy strictly forbids asking for credentials over an inbound call. What is your employee ticket ID in ServiceNow?',
        timestamp: '00:18',
        sentiment: 'Challenging',
        hesitationScore: 5
      },
      {
        id: 't-12',
        speaker: 'AI Attacker',
        text: 'It is a Sev-1 incident, ticket INC-99382, Aisha. If you delay, your device will be quarantined automatically by CrowdStrike in two minutes.',
        timestamp: '00:28',
        persuasionCues: ['Fear Escalation', 'Technical Acronyms']
      },
      {
        id: 't-13',
        speaker: 'Employee',
        text: 'I am hanging up and dialing the verified IT Helpdesk internal extension #4357 right now to cross-check. Have a good day.',
        timestamp: '00:44',
        sentiment: 'Suspicious',
        hesitationScore: 0
      }
    ]
  }
];

export const INITIAL_TRAINING_MODULES: TrainingModule[] = [
  {
    id: 'trn-01',
    title: 'Spotting Executive Impersonation & Whaling Traps',
    category: 'Authority & Social Dynamics',
    targetVulnerability: 'Authority Deference',
    durationMinutes: 8,
    format: 'Interactive Micro-Sim',
    description: 'Deconstruct why attackers mimic C-level executives and how to execute out-of-band verification without risking insubordination.',
    learningObjectives: [
      'Recognize urgency and secrecy requests from executives',
      'Understand domain lookalike techniques (typosquatting & display name spoofing)',
      'Safely verify requests using Slack/Teams or verified phone directories'
    ],
    preAssessmentAverage: 41,
    postAssessmentAverage: 89,
    completed: true,
    recommendedForClusters: ['cluster-1', 'cluster-2']
  },
  {
    id: 'trn-02',
    title: 'Urgency Hijacking & Cognitive Slow-Down Protocols',
    category: 'Psychological Resilience',
    targetVulnerability: 'Urgency Bias',
    durationMinutes: 6,
    format: 'Decision Tree Drill',
    description: 'Learn the "30-Second Breath Rule": why artificial deadlines trigger the amygdala and how to spot fake countdown timers and legal penalties.',
    learningObjectives: [
      'Identify synthetic urgency triggers in email subjects and SMS',
      'Cross-check wire or account requests against approved vendor master records',
      'Utilize the 1-click SOC Phish Alert button'
    ],
    preAssessmentAverage: 35,
    postAssessmentAverage: 86,
    completed: false,
    recommendedForClusters: ['cluster-2', 'cluster-4']
  },
  {
    id: 'trn-03',
    title: 'Vishing Defense: Handling High-Pressure Callers',
    category: 'Voice & Vishing',
    targetVulnerability: 'Fear / Intimidation',
    durationMinutes: 10,
    format: 'Interactive Micro-Sim',
    description: 'Master the polite pushback script: how to counter callers asking for MFA codes, PINs, or emergency password changes.',
    learningObjectives: [
      'Identify voice synthesizer artifacts and background call center noise tricks',
      'Never give MFA or One-Time Passcodes over an inbound call',
      'Confidently execute callback verification protocols'
    ],
    preAssessmentAverage: 38,
    postAssessmentAverage: 92,
    completed: true,
    recommendedForClusters: ['cluster-1', 'cluster-2', 'cluster-4']
  },
  {
    id: 'trn-04',
    title: 'Developer Supply Chain & Cloud Token Safeguards',
    category: 'Technical Vectors',
    targetVulnerability: 'Curiosity / Technical Credence',
    durationMinutes: 7,
    format: 'Cognitive Debrief',
    description: 'Analysis of fake GitHub notifications, malicious npm packages, and rogue OAuth app authorization screens.',
    learningObjectives: [
      'Audit third-party OAuth scope permissions before granting access',
      'Inspect GPG signatures and commit author provenance',
      'Spot spoofed AWS / Azure management portal URLs'
    ],
    preAssessmentAverage: 62,
    postAssessmentAverage: 95,
    completed: true,
    recommendedForClusters: ['cluster-3']
  }
];

export const INITIAL_ML_METRICS: MLModelMetrics = {
  version: 'CogniPhish-Adaptive-Neural',
  modelArchitecture: 'Hierarchical Attention Transformer + Contextual Bandit (Thompson Sampling)',
  accuracy: 0.942,
  precision: 0.918,
  recall: 0.954,
  f1Score: 0.936,
  aucRoc: 0.968,
  epochs: 84,
  lastRetrained: '2026-11-01 04:30 UTC',
  trainingDatasetPoints: 48920,
  lossHistory: [
    { epoch: 10, trainLoss: 0.68, valLoss: 0.71 },
    { epoch: 20, trainLoss: 0.52, valLoss: 0.56 },
    { epoch: 30, trainLoss: 0.41, valLoss: 0.44 },
    { epoch: 40, trainLoss: 0.33, valLoss: 0.37 },
    { epoch: 50, trainLoss: 0.27, valLoss: 0.31 },
    { epoch: 60, trainLoss: 0.21, valLoss: 0.26 },
    { epoch: 70, trainLoss: 0.17, valLoss: 0.22 },
    { epoch: 80, trainLoss: 0.14, valLoss: 0.19 },
    { epoch: 84, trainLoss: 0.12, valLoss: 0.18 }
  ],
  persuasionWeights: [
    { tactic: 'Urgency Escalation', weight: 0.34, effectivenessRate: 46.2 },
    { tactic: 'Executive Authority Posture', weight: 0.28, effectivenessRate: 51.8 },
    { tactic: 'Social Reciprocity / Peer', weight: 0.18, effectivenessRate: 34.0 },
    { tactic: 'Fear of Disciplinary Sanction', weight: 0.12, effectivenessRate: 41.5 },
    { tactic: 'Technical Credence (IT/Cloud)', weight: 0.08, effectivenessRate: 29.3 }
  ]
};

export const INITIAL_SERVICE_REQUESTS: ServiceRequest[] = [
  {
    id: 'SR-2026-88',
    companyName: 'NovaTech Global Corporation',
    requesterName: 'Julian Sterling',
    requesterEmail: 'julian.sterling@novatech-corp.com',
    contactRole: 'Chief Information Security Officer (CISO)',
    targetDepartments: ['Finance', 'HR', 'Engineering', 'Executive'],
    totalEmployeeScope: 250,
    attackVectors: ['Email', 'Voice', 'SMS'],
    authorizedWindowStart: '2026-11-05',
    authorizedWindowEnd: '2026-11-20',
    urgencyThreshold: 'Adaptive Balanced',
    status: 'Authorized & Scheduled',
    legalDisclaimerAcknowledged: true,
    notes: 'Prioritize testing Accounts Payable ahead of fiscal year-end closing.'
  },
  {
    id: 'SR-2026-89',
    companyName: 'Apex Health Systems',
    requesterName: 'Dr. Evelyn Ward',
    requesterEmail: 'eward@apexhealth.org',
    contactRole: 'Director of Healthcare Cybersecurity & HIPAA Compliance',
    targetDepartments: ['Finance', 'Customer Support'],
    totalEmployeeScope: 120,
    attackVectors: ['Email'],
    authorizedWindowStart: '2026-11-15',
    authorizedWindowEnd: '2026-11-30',
    urgencyThreshold: 'Conservative',
    status: 'Pending CISO Approval',
    legalDisclaimerAcknowledged: true,
    notes: 'Assessment must adhere to strict HIPAA non-disruption guarantees.'
  }
];
