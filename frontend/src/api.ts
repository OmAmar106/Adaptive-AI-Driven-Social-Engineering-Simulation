export type User = { user_id: string; user_type: 'admin' | 'user' }

export type SimulationRequest = {
  request_id: string
  requested_by?: string
  company_name: string
  title: string
  objective: string
  employee_count: number
  status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'NEEDS_REVISION'
  original_filename: string
  authorization_confirmed?: boolean
  created_at: string
}

export type Employee = { employee_id: string; name: string; email: string; total_simulations: number }
export type Execution = { execution_id: string; request_id: string; status: string; channel: string; channel_selection_reason: string | null; dry_run: boolean | null; total_employees: number; completed_count: number; failed_count: number; created_at: string }
export type EmployeeResult = { result_id: string; employee_id: string; employee_name: string; employee_email: string; employee_phone: string | null; dry_run: boolean; status: string; delivery_status: string; outcome: string; email_delivered: boolean | null; email_image_loaded_at: string | null; email_opened: boolean; email_replied: boolean; replied_at: string | null; link_clicked: boolean; reported_phishing: boolean; simulated_data_submitted: boolean; selected_scenario: string | null; selected_persuasion_technique: string | null; selection_reason: string | null; error_message: string | null }
export type EmailReplyStatus = { result_id: string; replied: boolean; replied_at: string | null; outcome: string; source: 'current_mailbox' | 'stored' }
export type Recommendation = { employee_id: string; recommended_initial_training_type: string; ranking: Array<{ scam_type: string; probability: number }>; model_kind: 'synthetic_cold_start'; disclaimer: string }
export type ReportSummary = { total_simulations: number; completed: number; failed: number; pending: number }
export type BehaviorSummary = { email_opens: number; email_replies: number; link_clicks: number; phishing_reports: number; simulated_submissions: number; training_interactions: number }
export type SmsMessage = { id: string; direction: 'inbound' | 'outbound'; body: string; status: string; created_at: string }
export type SimulationHistory = { result_id: string; execution_id: string; channel: string; delivery_status: string; scenario: string | null; persuasion_technique: string | null; status: string; outcome: string; email_delivered: boolean | null; email_image_loaded_at: string | null; email_opened: boolean; email_replied: boolean; replied_at: string | null; link_clicked: boolean; reported_phishing: boolean; simulated_data_submitted: boolean; selection_reason: string | null; created_at: string; opened_at: string | null; clicked_at: string | null; reported_at: string | null; completed_at: string | null; sms_messages: SmsMessage[] }
export type EmployeeReport = { employee_id: string; name: string; email: string; summary: ReportSummary; behavior: BehaviorSummary; history: SimulationHistory[] }
export type VulnerabilityProfile = { employee_id: string; name: string; total_simulations: number; insufficient_data: boolean; confidence: string; vulnerabilities: Record<'urgency_susceptibility' | 'authority_susceptibility' | 'link_click_susceptibility' | 'data_submission_susceptibility' | 'reporting_weakness', number | null> }
export type CompanyAnalytics = { summary: ReportSummary & { total_employees: number }; behavior: BehaviorSummary }

const API_ROOT = import.meta.env.VITE_API_URL || '/api'

export class ApiError extends Error {
  constructor(message: string, public status: number) { super(message) }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem('aegis-token')
  const headers = new Headers(options.headers)
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type', 'application/json')
  const response = await fetch(`${API_ROOT}${path}`, { ...options, headers })
  if (response.status === 204) return undefined as T
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = data?.detail
    const message = Array.isArray(detail) ? detail.map((item: { msg?: string }) => item.msg).filter(Boolean).join('. ') : detail
    throw new ApiError(message || 'The server could not complete this request.', response.status)
  }
  return data as T
}

export const api = {
  login: (user_id: string, password: string) => request<{ access_token: string }>('/auth/login', { method: 'POST', body: JSON.stringify({ user_id, password }) }),
  register: async (user_id: string, password: string) => {
    await request<User>('/auth/register', { method: 'POST', body: JSON.stringify({ user_id, password }) })
    return request<{ access_token: string }>('/auth/login', { method: 'POST', body: JSON.stringify({ user_id, password }) })
  },
  me: () => request<User>('/auth/me'),
  myRequests: () => request<SimulationRequest[]>('/requests/my'),
  createRequest: (body: FormData) => request<SimulationRequest>('/requests/', { method: 'POST', body }),
  employees: () => request<{ total: number; employees: Employee[] }>('/employees/'),
  companyAnalytics: () => request<CompanyAnalytics>('/employees/analytics'),
  employeeReport: (id: string) => request<EmployeeReport>(`/employees/${id}/report`),
  vulnerabilityProfile: (id: string) => request<VulnerabilityProfile>(`/employees/${id}/vulnerability-profile`),
  recommendation: (body: object) => request<Recommendation>('/employees/training-recommendation', { method: 'POST', body: JSON.stringify(body) }),
  adminRequests: () => request<SimulationRequest[]>('/admin/requests'),
  review: (id: string, action: 'approve' | 'reject' | 'revision', reason?: string) => request<SimulationRequest>(`/admin/requests/${id}/${action}`, { method: 'PATCH', body: action === 'approve' ? undefined : JSON.stringify({ reason }) }),
  executions: () => request<{ total: number; executions: Execution[] }>('/executions/'),
  executionResults: (id: string) => request<EmployeeResult[]>(`/executions/${id}/employees`),
  emailReplyStatus: (resultId: string) => request<EmailReplyStatus>(`/email-replies/${resultId}`),
  launch: (requestId: string, body: object) => request<Execution>(`/executions/${requestId}/launch`, { method: 'POST', body: JSON.stringify(body) }),
  retry: (id: string) => request(`/executions/${id}/retry`, { method: 'POST' }),
}
