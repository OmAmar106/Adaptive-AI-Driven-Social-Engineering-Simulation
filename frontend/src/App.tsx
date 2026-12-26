import { FormEvent, useCallback, useEffect, useState } from 'react'
import { ArrowRight, Check, ChevronRight, FileUp, LogOut, RefreshCw, ShieldCheck, Sparkles, Users, X } from 'lucide-react'
import { api, ApiError, BehaviorSummary, CompanyAnalytics, Employee, EmployeeReport, EmployeeResult, Execution, Recommendation, ReportSummary, SimulationRequest, User, VulnerabilityProfile } from './api'

type View = 'requests' | 'employees' | 'reports' | 'recommend' | 'review' | 'executions'
const parseBackendDate = (value: string) => {
  // SQLite responses can contain a UTC value without a trailing offset.
  // Treat those values as UTC before converting them for display.
  const hasOffset = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)
  return new Date(hasOffset ? value : `${value}Z`)
}
const formatDate = (value: string) => `${new Intl.DateTimeFormat('en-IN', {
  timeZone: 'Asia/Kolkata',
  day: 'numeric',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
  hour12: true,
}).format(parseBackendDate(value))} IST`
const labelize = (value: string) => value.replace(/_/g, ' ').replace(/\b\w/g, (letter: string) => letter.toUpperCase())

function Notice({ message, tone = 'error' }: { message: string; tone?: 'error' | 'success' }) {
  return <div className={`notice notice--${tone}`} role={tone === 'error' ? 'alert' : 'status'}>{message}</div>
}
function Status({ value }: { value: string }) { return <span className={`status status--${value.toLowerCase()}`}>{labelize(value)}</span> }

function Auth({ onAuthenticated }: { onAuthenticated: (token: string) => Promise<void> }) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError('')
    const form = new FormData(event.currentTarget)
    try { const response = await api[mode](String(form.get('user_id')), String(form.get('password'))); await onAuthenticated(response.access_token) }
    catch (err) { setError(err instanceof Error ? err.message : 'Unable to sign in.') }
    finally { setBusy(false) }
  }
  return <main className="auth-shell">
    <section className="auth-intro" aria-labelledby="auth-title"><a className="brand" href="#auth-title"><span className="brand-mark"><ShieldCheck size={20} /></span>Aegis</a><div><p className="eyebrow">Authorized security training</p><h1 id="auth-title">Prepare people before an attack tests them.</h1><p className="auth-copy">Plan approved simulations, review employee outcomes, and choose a safer first training path from one focused workspace.</p></div><p className="fine-print">For authorized defensive awareness programs only.</p></section>
    <section className="auth-panel" aria-label="Account access"><div className="auth-form-wrap"><p className="eyebrow">Workspace access</p><h2>{mode === 'login' ? 'Sign in' : 'Create an account'}</h2><p className="muted">Use your organization-issued user ID.</p>{error && <Notice message={error} />}<form onSubmit={submit} className="form-stack"><label>User ID<input name="user_id" autoComplete="username" spellCheck={false} required autoFocus /></label><label>Password<span className="password-field"><input name="password" type={showPassword ? 'text' : 'password'} minLength={8} autoComplete={mode === 'login' ? 'current-password' : 'new-password'} required /><button type="button" className="text-button" onClick={() => setShowPassword((value) => !value)}>{showPassword ? 'Hide' : 'Show'}</button></span></label><button className="primary-button" disabled={busy}>{busy ? 'Please wait…' : mode === 'login' ? 'Sign in' : 'Create account'}<ArrowRight size={17} /></button></form><button className="switch-auth" onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError('') }}>{mode === 'login' ? 'Need an account? Create one' : 'Already registered? Sign in'}</button></div></section>
  </main>
}

function RequestWorkspace() {
  const [items, setItems] = useState<SimulationRequest[]>([]), [showForm, setShowForm] = useState(false), [error, setError] = useState(''), [busy, setBusy] = useState(false)
  const load = useCallback(() => api.myRequests().then(setItems).catch((err) => setError(err.message)), [])
  useEffect(() => { void load() }, [load])
  async function submit(event: FormEvent<HTMLFormElement>) { event.preventDefault(); setBusy(true); setError(''); try { await api.createRequest(new FormData(event.currentTarget)); setShowForm(false); await load() } catch (err) { setError(err instanceof Error ? err.message : 'Could not submit request.') } finally { setBusy(false) } }
  return <><header className="page-head"><div><p className="eyebrow">Campaign requests</p><h1>Training simulations</h1><p>Submit an authorized employee list and follow its review status.</p></div><button className="primary-button" onClick={() => setShowForm(!showForm)}><FileUp size={17} />{showForm ? 'Close form' : 'New request'}</button></header>{error && <Notice message={error} />}{showForm && <form className="panel request-form" onSubmit={submit}><div className="form-grid"><label>Company name<input name="company_name" minLength={2} required /></label><label>Request title<input name="title" minLength={3} required /></label></div><label>Training objective<textarea name="objective" minLength={10} rows={3} required placeholder="What should this authorized exercise measure?" /></label><label>Employee CSV<input name="file" type="file" accept=".csv,text/csv" required /><span className="field-help">Use the accepted employee schema. <a href="/test-employees.csv" download>Download a sample CSV</a>.</span></label><label className="check-row"><input name="authorization_confirmed" type="checkbox" value="true" required /><span>I confirm that the organization authorizes this simulation and the use of this employee data.</span></label><button className="primary-button" disabled={busy}>{busy ? 'Submitting…' : 'Submit for review'}<ArrowRight size={17} /></button></form>}<div className="table-region" role="region" aria-label="Simulation requests" tabIndex={0}><table><thead><tr><th>Request</th><th>Employees</th><th>Submitted</th><th>Status</th></tr></thead><tbody>{items.map((item) => <tr key={item.request_id}><th scope="row"><strong>{item.title}</strong><span>{item.company_name}</span></th><td data-label="Employees">{item.employee_count}</td><td data-label="Submitted">{formatDate(item.created_at)}</td><td data-label="Status"><Status value={item.status} /></td></tr>)}</tbody></table>{!items.length && <div className="empty">No requests yet. Submit an authorized CSV to begin.</div>}</div></>
}

function EmployeesWorkspace() {
  const [data, setData] = useState<{ total: number; employees: Employee[] } | null>(null), [error, setError] = useState('')
  useEffect(() => { api.employees().then(setData).catch((err) => setError(err.message)) }, [])
  return <><header className="page-head"><div><p className="eyebrow">Employee outcomes</p><h1>Employee directory</h1><p>Employees appear here after an authorized CSV is submitted.</p></div>{data && <span className="total-count">{data.total} employees</span>}</header>{error && <Notice message={error} />}<div className="table-region" role="region" aria-label="Employee directory" tabIndex={0}><table><thead><tr><th>Employee</th><th>Email</th><th>Completed simulations</th></tr></thead><tbody>{data?.employees.map((employee) => <tr key={employee.employee_id}><th scope="row">{employee.name}</th><td data-label="Email">{employee.email}</td><td data-label="Completed simulations">{employee.total_simulations}</td></tr>)}</tbody></table>{data && !data.employees.length && <div className="empty">No employees have been added yet.</div>}</div></>
}

const percent = (value: number, total: number) => total ? Math.round((value / total) * 100) : 0
const eventTime = (value: string | null) => value ? formatDate(value) : 'Not recorded'

function OutcomeChart({ summary }: { summary: ReportSummary }) {
  const radius = 43, circumference = 2 * Math.PI * radius, total = summary.total_simulations
  const segments = [{ label: 'Completed', value: summary.completed, className: 'chart-completed' }, { label: 'Failed', value: summary.failed, className: 'chart-failed' }, { label: 'Pending', value: summary.pending, className: 'chart-pending' }]
  let offset = 0
  return <section className="report-card chart-card"><div><p className="eyebrow">Simulation outcomes</p><h3>Completion</h3></div><div className="donut-layout"><div className="donut"><svg viewBox="0 0 100 100" role="img" aria-label={`${summary.completed} completed, ${summary.failed} failed, ${summary.pending} pending`}><circle className="chart-track" cx="50" cy="50" r={radius} />{segments.map((segment) => { const length = total ? (segment.value / total) * circumference : 0; const currentOffset = offset; offset += length; return <circle key={segment.label} className={segment.className} cx="50" cy="50" r={radius} strokeDasharray={`${length} ${circumference - length}`} strokeDashoffset={-currentOffset} /> })}</svg><span><strong>{total}</strong><small>Total</small></span></div><div className="chart-legend">{segments.map((segment) => <div key={segment.label}><i className={segment.className} /><span>{segment.label}</span><strong>{segment.value}</strong></div>)}</div></div></section>
}

function BehaviorChart({ behavior, total }: { behavior: BehaviorSummary; total: number }) {
  const rows: Array<[string, number]> = [['Email replies', behavior.email_replies], ['Link clicks', behavior.link_clicks], ['Data submissions', behavior.simulated_submissions], ['Phishing reports', behavior.phishing_reports], ['Training viewed', behavior.training_interactions]]
  return <section className="report-card chart-card"><div><p className="eyebrow">Observed behavior</p><h3>Interactions per simulation</h3></div><div className="bar-chart">{rows.map(([label, value]) => <div key={label}><div><span>{label}</span><strong>{value} <small>({percent(value, total)}%)</small></strong></div><div className="bar-track"><i style={{ width: `${percent(value, total)}%` }} /></div></div>)}</div></section>
}

function VulnerabilityChart({ profile }: { profile: VulnerabilityProfile }) {
  const labels: Record<keyof VulnerabilityProfile['vulnerabilities'], string> = { urgency_susceptibility: 'Urgency susceptibility', authority_susceptibility: 'Authority susceptibility', link_click_susceptibility: 'Link-click susceptibility', data_submission_susceptibility: 'Data-submission susceptibility', reporting_weakness: 'Reporting weakness' }
  const confidenceLabel = profile.confidence === 'NONE' ? 'No evidence' : `${profile.confidence} confidence`
  return <section className="report-card vulnerability-card"><div className="card-head"><div><p className="eyebrow">Measured vulnerability</p><h3>Behavioral indicators</h3></div><span className="confidence">{confidenceLabel}</span></div>{profile.insufficient_data && <p className="data-note">{profile.confidence === 'NONE' ? 'No click, simulated submission, or phishing report has been recorded for this employee.' : 'More observed employee actions are needed for a reliable profile.'}</p>}<div className="bar-chart vulnerability-bars">{Object.entries(profile.vulnerabilities).map(([key, value]) => <div key={key}><div><span>{labels[key as keyof typeof labels]}</span><strong>{value === null ? 'Not measured' : `${value}%`}</strong></div><div className="bar-track"><i style={{ width: `${value || 0}%` }} /></div></div>)}</div></section>
}

function SmsThread({ messages }: { messages: EmployeeReport['history'][number]['sms_messages'] }) {
  if (!messages.length) return null
  return <div className="sms-thread"><span>SMS conversation</span>{messages.map((message, index) => <div className={`sms-message sms-message--${message.direction}`} key={message.id}><strong>{message.direction === 'inbound' ? 'Employee reply' : index === 0 ? 'Simulation message' : 'AI response'}</strong><p>{message.body}</p><small>{formatDate(message.created_at)} · {labelize(message.status)}</small></div>)}</div>
}

function ReportsWorkspace() {
  const [employees, setEmployees] = useState<Employee[]>([]), [selectedId, setSelectedId] = useState(''), [report, setReport] = useState<EmployeeReport | null>(null), [profile, setProfile] = useState<VulnerabilityProfile | null>(null), [company, setCompany] = useState<CompanyAnalytics | null>(null), [loading, setLoading] = useState(true), [error, setError] = useState('')
  useEffect(() => { Promise.all([api.employees(), api.companyAnalytics()]).then(([directory, analytics]) => { setEmployees(directory.employees); setCompany(analytics); if (directory.employees[0]) setSelectedId(directory.employees[0].employee_id) }).catch((err) => setError(err.message)).finally(() => setLoading(false)) }, [])
  useEffect(() => { if (!selectedId) return; setLoading(true); setError(''); setReport(null); setProfile(null); Promise.all([api.employeeReport(selectedId), api.vulnerabilityProfile(selectedId)]).then(([nextReport, nextProfile]) => { setReport(nextReport); setProfile(nextProfile) }).catch((err) => setError(err.message)).finally(() => setLoading(false)) }, [selectedId])
  const total = report?.summary.total_simulations || 0
  return <>
    <header className="page-head"><div><p className="eyebrow">Live simulation evidence</p><h1>Employee reports</h1><p>Performance, interaction history, and vulnerability indicators calculated from recorded simulations.</p></div></header>
    {error && <Notice message={error} />}
    {company && <section className="company-summary" aria-label="Company summary"><div><span>Employees</span><strong>{company.summary.total_employees}</strong></div><div><span>Live simulations</span><strong>{company.summary.total_simulations}</strong></div><div><span>Link clicks</span><strong>{company.behavior.link_clicks}</strong></div><div><span>Phishing reports</span><strong>{company.behavior.phishing_reports}</strong></div></section>}
    <div className="reports-layout">
      <aside className="employee-picker"><div><p className="eyebrow">Directory</p><h2>Select an employee</h2></div>{employees.map((employee) => <button key={employee.employee_id} className={selectedId === employee.employee_id ? 'is-selected' : ''} onClick={() => setSelectedId(employee.employee_id)}><span><strong>{employee.name}</strong><small>{employee.email}</small></span><span>{employee.total_simulations} runs<ChevronRight size={15} /></span></button>)}</aside>
      <div className="employee-report">{loading && !report ? <div className="empty">Loading report…</div> : report && profile ? <>
        <section className="report-identity"><div><p className="eyebrow">Individual report</p><h2>{report.name}</h2><a href={`mailto:${report.email}`}>{report.email}</a><span>{report.employee_id}</span></div><div className="report-period"><span>Evidence base</span><strong>{total} live simulations</strong></div></section>
        <section className="metric-grid"><div><span>Completed</span><strong>{report.summary.completed}</strong><small>{percent(report.summary.completed, total)}% of runs</small></div><div><span>Link clicks</span><strong>{report.behavior.link_clicks}</strong><small>{percent(report.behavior.link_clicks, total)}% of runs</small></div><div><span>Data submitted</span><strong>{report.behavior.simulated_submissions}</strong><small>{percent(report.behavior.simulated_submissions, total)}% of runs</small></div><div><span>Reported phishing</span><strong>{report.behavior.phishing_reports}</strong><small>{percent(report.behavior.phishing_reports, total)}% of runs</small></div></section>
        {total === 0 && <div className="data-note report-zero">No live results are available yet. Complete a simulation to populate performance metrics.</div>}
        <div className="report-charts"><OutcomeChart summary={report.summary} /><BehaviorChart behavior={report.behavior} total={total} /></div>
        <VulnerabilityChart profile={profile} />
        <section className="history-section"><div className="card-head"><div><p className="eyebrow">Evidence ledger</p><h3>Simulation history</h3></div><span>{report.history.length} records</span></div><div className="table-region" role="region" aria-label={`${report.name} simulation history`} tabIndex={0}><table className="history-table"><thead><tr><th>Simulation</th><th>Delivery</th><th>Clicked</th><th>Submitted</th><th>Reported</th><th>Completed</th></tr></thead><tbody>{report.history.map((item) => <tr key={item.result_id}><th scope="row"><strong>{item.scenario || 'Scenario unavailable'}</strong><span>{item.channel} · {item.persuasion_technique ? labelize(item.persuasion_technique) : 'Technique unavailable'}</span>{item.selection_reason && <small>{item.selection_reason}</small>}<SmsThread messages={item.sms_messages} /></th><td data-label="Delivery"><Status value={item.delivery_status} /></td><td data-label="Clicked">{item.link_clicked ? eventTime(item.clicked_at) : 'No'}</td><td data-label="Submitted">{item.simulated_data_submitted ? 'Yes' : 'No'}</td><td data-label="Reported">{item.reported_phishing ? eventTime(item.reported_at) : 'No'}</td><td data-label="Completed">{eventTime(item.completed_at)}</td></tr>)}</tbody></table>{!report.history.length && <div className="empty">No live simulation history for this employee.</div>}</div></section>
      </> : <div className="empty">Select an employee to open their report.</div>}</div>
    </div>
  </>
}

const initialProfile = { employee_id: '', name: '', email: '', department: '', job_role: '', location: '', preferred_language: 'en', seniority_level: 'Individual Contributor', employment_type: 'Permanent', work_mode: 'Hybrid', handles_payments: false, external_communication_level: 'Medium', privileged_system_access: false, age: 30, description: '' }
function RecommendationWorkspace() {
  const [profile, setProfile] = useState(initialProfile), [result, setResult] = useState<Recommendation | null>(null), [error, setError] = useState(''), [busy, setBusy] = useState(false)
  const update = (name: string, value: string | number | boolean) => setProfile((current) => ({ ...current, [name]: value }))
  async function submit(event: FormEvent) { event.preventDefault(); setBusy(true); setError(''); setResult(null); try { setResult(await api.recommendation(profile)) } catch (err) { setError(err instanceof Error ? err.message : 'Could not generate a recommendation.') } finally { setBusy(false) } }
  return <><header className="page-head"><div><p className="eyebrow">Before the first simulation</p><h1>Initial training recommendation</h1><p>Use company-known details only. No simulation outcome or message text is required.</p></div></header>{error && <Notice message={error} />}<div className="recommend-layout"><form className="panel profile-form" onSubmit={submit}><div className="form-grid"><label>Employee ID<input value={profile.employee_id} onChange={(e) => update('employee_id', e.target.value)} required /></label><label>Full name<input value={profile.name} autoComplete="name" onChange={(e) => update('name', e.target.value)} required /></label><label>Email<input type="email" value={profile.email} autoComplete="email" onChange={(e) => update('email', e.target.value)} required /></label><label>Age<input type="number" min={18} max={80} value={profile.age} onChange={(e) => update('age', Number(e.target.value))} required /></label><label>Department<input value={profile.department} onChange={(e) => update('department', e.target.value)} required /></label><label>Job role<input value={profile.job_role} onChange={(e) => update('job_role', e.target.value)} required /></label><label>Location<input value={profile.location} onChange={(e) => update('location', e.target.value)} required /></label><label>Language code<input value={profile.preferred_language} minLength={2} maxLength={10} onChange={(e) => update('preferred_language', e.target.value)} required /></label><Select label="Seniority" value={profile.seniority_level} options={['Individual Contributor', 'Manager', 'Executive']} onChange={(v) => update('seniority_level', v)} /><Select label="Employment type" value={profile.employment_type} options={['Permanent', 'Contractor']} onChange={(v) => update('employment_type', v)} /><Select label="Work mode" value={profile.work_mode} options={['Office', 'Hybrid', 'Remote']} onChange={(v) => update('work_mode', v)} /><Select label="External communication" value={profile.external_communication_level} options={['Low', 'Medium', 'High']} onChange={(v) => update('external_communication_level', v)} /></div><label>Employee description<textarea value={profile.description} onChange={(e) => update('description', e.target.value)} rows={4} required placeholder="Responsibilities, systems used, and normal work context." /></label><div className="check-grid"><label className="check-row"><input type="checkbox" checked={profile.handles_payments} onChange={(e) => update('handles_payments', e.target.checked)} />Handles payments</label><label className="check-row"><input type="checkbox" checked={profile.privileged_system_access} onChange={(e) => update('privileged_system_access', e.target.checked)} />Privileged system access</label></div><button className="primary-button" disabled={busy}>{busy ? 'Evaluating…' : 'Generate recommendation'}<Sparkles size={17} /></button></form>{result ? <aside className="result-panel" aria-live="polite"><span className="result-icon"><Sparkles size={22} /></span><p className="eyebrow">Recommended first module</p><h2>{labelize(result.recommended_initial_training_type)}</h2><div className="ranking">{result.ranking.map((item) => <div key={item.scam_type}><div><span>{labelize(item.scam_type)}</span><strong>{Math.round(item.probability * 100)}%</strong></div><progress max="1" value={item.probability}>{Math.round(item.probability * 100)}%</progress></div>)}</div><p className="disclaimer">{result.disclaimer}</p></aside> : <aside className="result-placeholder"><Sparkles size={22} /><h2>Recommendation appears here</h2><p>Complete the employee profile to rank suitable awareness modules.</p></aside>}</div></>
}
function Select({ label, value, options, onChange }: { label: string; value: string; options: string[]; onChange: (value: string) => void }) { return <label>{label}<select value={value} onChange={(e) => onChange(e.target.value)}>{options.map((option) => <option key={option}>{option}</option>)}</select></label> }

function AdminReview() {
  const [items, setItems] = useState<SimulationRequest[]>([]), [error, setError] = useState(''), [launching, setLaunching] = useState<SimulationRequest | null>(null)
  const load = useCallback(() => api.adminRequests().then(setItems).catch((err) => setError(err.message)), [])
  useEffect(() => { void load() }, [load])
  async function review(item: SimulationRequest, action: 'approve' | 'reject' | 'revision') { const reason = action === 'approve' ? undefined : window.prompt(action === 'reject' ? 'Reason for rejection' : 'Requested revision') || ''; if (action !== 'approve' && (!reason || reason.length < 5)) return; try { await api.review(item.request_id, action, reason); await load() } catch (err) { setError(err instanceof Error ? err.message : 'Review failed.') } }
  async function launch(event: FormEvent<HTMLFormElement>) { event.preventDefault(); if (!launching) return; const values = new FormData(event.currentTarget); try { await api.launch(launching.request_id, { channel: values.get('channel') }); setLaunching(null) } catch (err) { setError(err instanceof Error ? err.message : 'Launch failed.') } }
  return <><header className="page-head"><div><p className="eyebrow">Administrator</p><h1>Review requests</h1><p>Confirm authorization and scope before any simulation is launched.</p></div></header>{error && <Notice message={error} />}<div className="review-list">{items.map((item) => <article className="review-row" key={item.request_id}><div><div className="review-title"><h2>{item.title}</h2><Status value={item.status} /></div><p>{item.objective}</p><span>{item.company_name} · {item.employee_count} employees · {formatDate(item.created_at)}</span></div><div className="row-actions">{item.status === 'PENDING' && <><button className="quiet-button" onClick={() => review(item, 'revision')}>Request changes</button><button className="danger-button" onClick={() => review(item, 'reject')}><X size={16} />Reject</button><button className="primary-button" onClick={() => review(item, 'approve')}><Check size={16} />Approve</button></>}{item.status === 'APPROVED' && <button className="primary-button" onClick={() => setLaunching(item)}>Launch model assessment<ChevronRight size={16} /></button>}</div></article>)}</div>{launching && <div className="modal-backdrop"><section className="modal" role="dialog" aria-modal="true" aria-labelledby="launch-title"><button className="modal-close" onClick={() => setLaunching(null)} aria-label="Close"><X /></button><p className="eyebrow">Approved request</p><h2 id="launch-title">Launch live model assessment</h2><p className="muted">{launching.title}</p><div className="model-selection-note"><Sparkles size={19} /><p>This launches real delivery to the selected employees. The model selects each employee’s scenario and persuasion technique. Automatic delivery chooses SMS only when every employee has a valid phone number and most model recommendations fit SMS.</p></div><form className="form-stack" onSubmit={launch}><label>Delivery channel<select name="channel" defaultValue="AUTO"><option value="AUTO">Automatic — model decides</option><option value="EMAIL">Email only</option><option value="SMS">SMS only</option></select><span className="field-help">Email recipients must be included in APPROVED_RECIPIENTS. SMS-only runs require a valid phone number for every employee.</span></label><button className="primary-button">Send live simulation<ArrowRight size={17} /></button></form></section></div>}</>
}

function DeliveryStatus({ result }: { result: EmployeeResult }) {
  const delivery = result.delivery_status.toUpperCase()
  if (delivery === 'FAILED' || result.status === 'FAILED') return <span className="delivery delivery--failed">Delivery failed</span>
  if (delivery === 'GENERATED') return <span className="delivery delivery--generated">Generated — not sent</span>
  if (delivery === 'DELIVERED') return <span className="delivery delivery--delivered">Delivered</span>
  if (delivery === 'ACCEPTED' || delivery === 'SENT') return <span className="delivery delivery--delivered">{delivery === 'ACCEPTED' ? 'Accepted by provider' : 'Sent'}</span>
  return <span className="delivery">Pending</span>
}

function ExecutionsWorkspace() {
  const [items, setItems] = useState<Execution[]>([]), [results, setResults] = useState<EmployeeResult[] | null>(null), [selected, setSelected] = useState<Execution | null>(null), [error, setError] = useState('')
  const [checkingReply, setCheckingReply] = useState<string | null>(null)
  const load = useCallback(() => api.executions().then((data) => setItems(data.executions)).catch((err) => setError(err.message)), [])
  useEffect(() => { void load() }, [load])
  async function inspect(item: Execution) { setSelected(item); setResults(null); try { setResults(await api.executionResults(item.execution_id)) } catch (err) { setError(err instanceof Error ? err.message : 'Could not load results.') } }
  async function checkReply(result: EmployeeResult) {
    setCheckingReply(result.result_id); setError('')
    try {
      const status = await api.emailReplyStatus(result.result_id)
      setResults((current) => current?.map((item) => item.result_id === result.result_id
        ? { ...item, email_replied: status.replied, replied_at: status.replied_at, outcome: status.replied ? status.outcome : item.outcome }
        : item) || null)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not check the reply mailbox.') }
    finally { setCheckingReply(null) }
  }
  return <>
    <header className="page-head"><div><p className="eyebrow">Administrator</p><h1>Executions</h1><p>See who was targeted, what the model selected, and whether a message was generated or delivered.</p></div><button className="quiet-button" onClick={load}><RefreshCw size={16} />Refresh executions</button></header>
    {error && <Notice message={error} />}
    <div className="execution-grid">
      <div className="execution-list">{items.map((item) => <button key={item.execution_id} className={`execution-row ${selected?.execution_id === item.execution_id ? 'is-selected' : ''}`} onClick={() => inspect(item)}><span><strong>{item.channel} simulation</strong><small>{formatDate(item.created_at)}</small></span><span><Status value={item.status} /><small>{item.completed_count}/{item.total_employees} complete</small></span><ChevronRight size={17} /></button>)}</div>
      <aside className="execution-detail">{selected ? <>
        <div className="detail-head"><div><p className="eyebrow">Execution detail</p><h2>{selected.channel} · {selected.total_employees} employees</h2><span className="execution-mode">{selected.dry_run ? 'Dry run — no messages delivered' : 'Live delivery'}</span>{selected.channel_selection_reason && <p className="selection-reason">{selected.channel_selection_reason}</p>}</div><div className="detail-actions"><button className="quiet-button" onClick={() => inspect(selected)}><RefreshCw size={15} />Refresh results</button>{selected.status === 'FAILED' && <button className="quiet-button" onClick={() => api.retry(selected.execution_id).then(load).catch((err) => setError(err.message))}>Retry failed</button>}</div></div>
        {results ? <div className="result-list">{results.map((result) => <article className="result-item" key={result.result_id}><header><div><strong>{result.employee_name}</strong><a href={`mailto:${result.employee_email}`}>{result.employee_email}</a>{result.employee_phone && <a href={`tel:${result.employee_phone}`}>{result.employee_phone}</a>}<small>{result.employee_id}</small></div><div><Status value={result.status} /><DeliveryStatus result={result} /></div></header><dl><div><dt>Model-selected scenario</dt><dd>{result.selected_scenario || 'Waiting for model'}</dd></div><div><dt>Persuasion technique</dt><dd>{result.selected_persuasion_technique ? labelize(result.selected_persuasion_technique) : 'Waiting for model'}</dd></div>{selected.channel === 'EMAIL' && !selected.dry_run && <div><dt>Footer image</dt><dd>{result.email_image_loaded_at ? `Loaded ? ${formatDate(result.email_image_loaded_at)}` : 'No load recorded'}<small>Mail apps can load images automatically.</small></dd></div>}{selected.channel === 'EMAIL' && !selected.dry_run && <div><dt>Email reply</dt><dd>{result.email_replied ? `Replied${result.replied_at ? ` · ${formatDate(result.replied_at)}` : ''}` : 'No reply detected'}</dd></div>}</dl>{selected.channel === 'EMAIL' && !selected.dry_run && result.email_delivered && <button className="quiet-button" disabled={checkingReply === result.result_id} onClick={() => checkReply(result)}><RefreshCw size={15} />{checkingReply === result.result_id ? 'Checking mailbox…' : 'Check for reply'}</button>}{result.selection_reason && <p className="selection-reason">{result.selection_reason}</p>}{result.error_message && <p className="result-error">{result.error_message}</p>}</article>)}</div> : <div className="empty">Loading results…</div>}
      </> : <div className="empty"><Users size={22} />Select an execution to inspect recipients and model results.</div>}</aside>
    </div>
  </>
}

function App() {
  const [user, setUser] = useState<User | null>(null), [checking, setChecking] = useState(true), [view, setView] = useState<View>('requests'), [sessionError, setSessionError] = useState('')
  const establishSession = useCallback(async (token?: string) => { if (token) localStorage.setItem('aegis-token', token); try { const next = await api.me(); setUser(next); setView(next.user_type === 'admin' ? 'review' : 'requests'); setSessionError('') } catch (err) { localStorage.removeItem('aegis-token'); setUser(null); if (token || (err instanceof ApiError && err.status !== 401)) setSessionError(err instanceof Error ? err.message : 'Could not start your session.') } finally { setChecking(false) } }, [])
  useEffect(() => { void establishSession() }, [establishSession])
  if (checking) return <div className="loading-screen"><span className="brand-mark"><ShieldCheck size={21} /></span><span>Opening workspace…</span></div>
  if (!user) return <>{sessionError && <div className="session-notice"><Notice message={sessionError} /></div>}<Auth onAuthenticated={establishSession} /></>
  const nav: Array<{ id: View; label: string }> = user.user_type === 'admin' ? [{ id: 'review', label: 'Requests' }, { id: 'executions', label: 'Executions' }] : [{ id: 'requests', label: 'Requests' }, { id: 'employees', label: 'Employees' }, { id: 'reports', label: 'Reports' }, { id: 'recommend', label: 'Initial training' }]
  return <div className="app-shell"><header className="topbar"><a className="brand" href="#main"><span className="brand-mark"><ShieldCheck size={19} /></span>Aegis</a><nav aria-label="Primary navigation">{nav.map((item) => <button key={item.id} aria-current={view === item.id ? 'page' : undefined} onClick={() => setView(item.id)}>{item.label}</button>)}</nav><div className="account"><span><strong>{user.user_id}</strong><small>{user.user_type}</small></span><button aria-label="Sign out" onClick={() => { localStorage.removeItem('aegis-token'); setUser(null) }}><LogOut size={18} /></button></div></header><main id="main" className="workspace">{view === 'requests' && <RequestWorkspace />}{view === 'employees' && <EmployeesWorkspace />}{view === 'reports' && <ReportsWorkspace />}{view === 'recommend' && <RecommendationWorkspace />}{view === 'review' && <AdminReview />}{view === 'executions' && <ExecutionsWorkspace />}</main></div>
}
export default App
