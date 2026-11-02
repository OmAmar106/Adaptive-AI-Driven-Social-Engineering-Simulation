export type RiskTier = 'Critical' | 'High' | 'Medium' | 'Resilient';

export type AttackVector = 'Email' | 'Voice' | 'SMS';

export type PersuasionTactic = 
  | 'Authority' 
  | 'Urgency' 
  | 'Peer Pressure' 
  | 'Curiosity' 
  | 'Fear' 
  | 'Greed / Reward' 
  | 'Technical Verification';

export interface EmployeeVulnerabilities {
  urgencyBias: number;        // 0 - 100
  authorityDeference: number; // 0 - 100
  lackOfVerification: number; // 0 - 100
  peerProof: number;          // 0 - 100
  greedCuriosity: number;     // 0 - 100
  fearIntimidation: number;   // 0 - 100
}

export interface EmployeeStats {
  simulationsReceived: number;
  detectedCount: number;
  unsafeActionsCount: number;
  avgTimeToReportSec: number;
  lastTrainedAt: string;
  trainingCompletedCount: number;
  compromiseRate: number;     // percentage
}

export interface Employee {
  id: string;
  name: string;
  email: string;
  phone: string;
  department: 'Finance' | 'HR' | 'Engineering' | 'Executive' | 'Sales & Marketing' | 'Legal & Compliance' | 'Customer Support';
  role: string;
  avatar: string;
  riskScore: number;          // 0 - 100 (higher = safer / more resilient)
  riskTier: RiskTier;
  clusterId: string;
  clusterName: string;
  vulnerabilities: EmployeeVulnerabilities;
  stats: EmployeeStats;
  tags: string[];
}

export interface Cluster {
  id: string;
  name: string;
  description: string;
  employeeCount: number;
  primaryVulnerability: string;
  secondaryVulnerability: string;
  avgRiskScore: number;
  recommendedTactic: string;
  color: string;
  recommendedTraining: string;
}

export interface SimulationEvent {
  id: string;
  timestamp: string;
  employeeId: string;
  employeeName: string;
  employeeEmail: string;
  department: string;
  campaignId: string;
  campaignTitle: string;
  vector: AttackVector;
  tactic: PersuasionTactic;
  urgencyLevel: 'Low' | 'Moderate' | 'Urgent' | 'Critical';
  stage: number;
  action: 'Sent' | 'Delivered' | 'Opened' | 'Link Clicked' | 'Credentials Submitted' | 'Reported' | 'Ignored' | 'Challenged Attacker';
  isUnsafe: boolean;
  timeToReactSec?: number;
}

export interface SimulationCampaign {
  id: string;
  title: string;
  description: string;
  targetDepts: string[];
  status: 'Draft' | 'Active' | 'Paused' | 'Completed';
  attackVectors: AttackVector[];
  startDate: string;
  totalTargets: number;
  openedCount: number;
  compromisedCount: number;
  reportedCount: number;
  avgDetectionTimeSec: number;
  adaptiveEscalationEnabled: boolean;
}

export interface AdaptiveStep {
  stepNumber: number;
  tactic: PersuasionTactic;
  persona: string;
  scenario: string;
  urgency: 'Subtle' | 'Moderate' | 'High' | 'Extreme';
  emailSubject?: string;
  emailPreview?: string;
  triggerCondition: string;
  aiReasoning: string;
}

export interface VishingTranscriptTurn {
  id: string;
  speaker: 'AI Attacker' | 'Employee';
  text: string;
  timestamp: string;
  persuasionCues?: string[];
  hesitationScore?: number; // 0 - 100
  sentiment?: 'Anxious' | 'Compliant' | 'Suspicious' | 'Neutral' | 'Challenging';
}

export interface VishingCallLog {
  id: string;
  callDate: string;
  employeeId: string;
  employeeName: string;
  employeeDept: string;
  phoneNumber: string;
  callerPersona: string;
  scenario: string;
  durationSec: number;
  outcome: 'Vulnerable (Compromised)' | 'Suspicious (Reported)' | 'Inconclusive (Hung Up)' | 'Resilient (Verified Caller)';
  riskPointsDeducted: number;
  language: string;
  audioVoice: string;
  transcript: VishingTranscriptTurn[];
}

export interface TrainingModule {
  id: string;
  title: string;
  category: string;
  targetVulnerability: string;
  durationMinutes: number;
  format: 'Interactive Micro-Sim' | 'Decision Tree Drill' | 'Cognitive Debrief';
  description: string;
  learningObjectives: string[];
  preAssessmentAverage: number;
  postAssessmentAverage: number;
  completed: boolean;
  recommendedForClusters: string[];
}

export interface MLModelMetrics {
  version: string;
  modelArchitecture: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1Score: number;
  aucRoc: number;
  epochs: number;
  lastRetrained: string;
  trainingDatasetPoints: number;
  lossHistory: { epoch: number; trainLoss: number; valLoss: number }[];
  persuasionWeights: { tactic: string; weight: number; effectivenessRate: number }[];
}

export interface ServiceRequest {
  id: string;
  companyName: string;
  requesterName: string;
  requesterEmail: string;
  contactRole: string;
  targetDepartments: string[];
  totalEmployeeScope: number;
  attackVectors: AttackVector[];
  authorizedWindowStart: string;
  authorizedWindowEnd: string;
  urgencyThreshold: 'Conservative' | 'Adaptive Balanced' | 'Aggressive Red-Team';
  status: 'Pending CISO Approval' | 'Authorized & Scheduled' | 'Active Testing' | 'Completed';
  legalDisclaimerAcknowledged: boolean;
  notes: string;
}

/* === Wireframe Specific Data Structures (Matching User Sketches) === */

export interface WireframeCallRecording {
  id: string;
  name: string;
  time: string;
  duration: string;
  phone: string;
  scenario: string;
  status: 'Compromised' | 'Resilient' | 'Suspicious';
  scriptText: string;
}

export interface WireframeMailSent {
  id: string;
  name: string;
  time: string;
  email: string;
  subject: string;
  content: string;
  response: 'Credentials Submitted' | 'Link Clicked' | 'Ignored';
  reported: boolean;
}

export interface WireframePastRequest {
  id: string;
  date: string; // dd/mm/yyyy
  description: string;
  status: 'Completed' | 'In Progress' | 'Pending Approval';
  targetCount: number;
  detectionRate: number;
  compromiseRate: number;
  avgResponseTimeSec: number;
  callRecordings: WireframeCallRecording[];
  mailsSent: WireframeMailSent[];
}

export interface ChatMessage {
  id: string;
  sender: 'user' | 'ai';
  text: string;
  timestamp: string;
}
