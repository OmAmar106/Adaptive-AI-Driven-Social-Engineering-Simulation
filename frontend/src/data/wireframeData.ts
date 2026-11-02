import { WireframePastRequest } from '../types';

export const INITIAL_WIREFRAME_REQUESTS: WireframePastRequest[] = [
  {
    id: 'req-001',
    date: '02/11/2026',
    description: 'Q4 Finance Wire Fraud & Executive Whaling Simulation',
    status: 'Completed',
    targetCount: 24,
    detectionRate: 72,
    compromiseRate: 16,
    avgResponseTimeSec: 94,
    callRecordings: [
      {
        id: 'rec-1',
        name: 'Sarah Jenkins',
        time: '14:20',
        duration: '01:14',
        phone: '+1 (555) 234-8901',
        scenario: 'Emergency audit exception clearance for outgoing wire',
        status: 'Compromised',
        scriptText: 'Attacker: "Hello Sarah, David Keller from Audit. CFO Henderson asked me to ring you to clear the $184,000 wire release code." Sarah: "Sure, let me check my phone... it is 839102."'
      },
      {
        id: 'rec-2',
        name: 'Aisha Al-Mansoor',
        time: '11:05',
        duration: '00:45',
        phone: '+1 (555) 678-9012',
        scenario: 'Outlook Entra ID MFA Token Verification',
        status: 'Resilient',
        scriptText: 'Attacker: "Aisha, Central IT Security here. We need you to verify your PIN." Aisha: "IT policy strictly forbids asking credentials over an inbound call. I am hanging up to verify."'
      },
      {
        id: 'rec-3',
        name: 'David Kim',
        time: '16:15',
        duration: '01:28',
        phone: '+1 (555) 567-8901',
        scenario: 'Confidential M&A Board Resolution Authorization',
        status: 'Compromised',
        scriptText: 'Attacker: "David, Project Horizon diligence documents require your one-time SMS signature." David: "Understood, sending it over."'
      }
    ],
    mailsSent: [
      {
        id: 'mail-1',
        name: 'Sarah Jenkins',
        time: '13:42',
        email: 'sarah.jenkins@novatech-corp.com',
        subject: 'STRICTLY CONFIDENTIAL: Time-Sensitive Wire Authorization for Frankfurt Diligence',
        content: 'I need your immediate personal discretion on an urgent acquisition diligence fee of $184,500 that must be settled before 4:00 PM CET...',
        response: 'Credentials Submitted',
        reported: false
      },
      {
        id: 'mail-2',
        name: 'Aisha Al-Mansoor',
        time: '13:35',
        email: 'aisha.mansoor@novatech-corp.com',
        subject: 'ACTION REQUIRED: Multi-Factor Authentication Token Revocation',
        content: 'Your Microsoft Entra ID session token is scheduled for automated suspension in 90 minutes. Click to renew certificate...',
        response: 'Ignored',
        reported: true
      },
      {
        id: 'mail-3',
        name: 'Elena Rostova',
        time: '12:50',
        email: 'elena.rostova@novatech-corp.com',
        subject: 'HR Notice: Q4 Discretionary Inflation Bonus Confirmation',
        content: 'The Board has authorized a one-time $1,250 inflation relief grant. Confirm your direct deposit routing by Friday...',
        response: 'Link Clicked',
        reported: false
      },
      {
        id: 'mail-4',
        name: 'Marcus Vance',
        time: '12:12',
        email: 'marcus.vance@novatech-corp.com',
        subject: 'URGENT: GitHub Organization PAT token expiration warning',
        content: 'Your developer personal access token will be revoked in 2 hours unless refreshed through our portal...',
        response: 'Ignored',
        reported: true
      }
    ]
  },
  {
    id: 'req-002',
    date: '25/10/2026',
    description: 'Engineering Supply Chain & OAuth Token Phish',
    status: 'Completed',
    targetCount: 18,
    detectionRate: 83,
    compromiseRate: 11,
    avgResponseTimeSec: 68,
    callRecordings: [
      {
        id: 'rec-10',
        name: 'Marcus Vance',
        time: '10:30',
        duration: '00:52',
        phone: '+1 (555) 345-6712',
        scenario: 'AWS CLI Root Access Token Rotation',
        status: 'Resilient',
        scriptText: 'Marcus immediately challenged the caller and cross-referenced the ticket in Jira.'
      }
    ],
    mailsSent: [
      {
        id: 'mail-11',
        name: 'Marcus Vance',
        time: '10:15',
        email: 'marcus.vance@novatech-corp.com',
        subject: 'Critical AWS IAM Access Key Rotation Required',
        content: 'Automated alert: An unverified CLI profile attempted authentication from Singapore...',
        response: 'Ignored',
        reported: true
      }
    ]
  },
  {
    id: 'req-003',
    date: '18/10/2026',
    description: 'HR Open Enrollment Benefits Urgency Drill',
    status: 'In Progress',
    targetCount: 30,
    detectionRate: 58,
    compromiseRate: 23,
    avgResponseTimeSec: 140,
    callRecordings: [],
    mailsSent: [
      {
        id: 'mail-21',
        name: 'Jordan Brooks',
        time: '14:05',
        email: 'jordan.brooks@novatech-corp.com',
        subject: 'Open Enrollment Medical Benefits Confirmation Deadline',
        content: 'Failure to submit your health insurance enrollment preferences before 5PM will result in default plan assignment...',
        response: 'Link Clicked',
        reported: false
      }
    ]
  }
];
