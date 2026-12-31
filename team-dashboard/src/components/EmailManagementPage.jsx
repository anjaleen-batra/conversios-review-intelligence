import { useMemo, useState } from 'react'
import { ArrowUpDown, Eye, FilterX, Mail, Search, Send, Clock3, X } from 'lucide-react'
import { emailRecords, emailStatuses, followUpStatuses } from '../data/emailManagementMockData'

const eligibilityCategories = [
  'Product Usage and Activity',
  'Milestone Achievers',
  'Subscription Lifecycle',
  'Positive Customer Support Experience',
]

const eligibilityTriggers = [
  { category: 'Product Usage and Activity', trigger: 'Successfully installed the plugin.' },
  { category: 'Product Usage and Activity', trigger: 'Used the plugin for at least one month.' },
  { category: 'Milestone Achievers', trigger: 'Achieved milestones such as 100 tracked conversions.' },
  { category: 'Subscription Lifecycle', trigger: 'Renewed or upgraded their subscription.' },
  { category: 'Positive Customer Support Experience', trigger: 'Support ticket successfully resolved.' },
  { category: 'Positive Customer Support Experience', trigger: 'Requested feature subsequently developed and released.' },
  { category: 'Positive Customer Support Experience', trigger: 'Reported plugin conflict or glitch successfully resolved by the team.' },
]

function EmailManagementPage() {
  const [search, setSearch] = useState('')
  const [emailStatus, setEmailStatus] = useState('')
  const [followUpStatus, setFollowUpStatus] = useState('')
  const [plugin, setPlugin] = useState('')
  const [platform, setPlatform] = useState('')
  const [targetPlatform, setTargetPlatform] = useState('')
  const [category, setCategory] = useState('')
  const [trigger, setTrigger] = useState('')
  const [sort, setSort] = useState({ key: 'createdDate', direction: 'desc' })
  const [selectedEmail, setSelectedEmail] = useState(null)

  const plugins = useMemo(() => [...new Set(emailRecords.map((record) => record.plugin))].sort(), [])
  const availableTriggers = category
    ? eligibilityTriggers.filter((item) => item.category === category)
    : eligibilityTriggers

  const filteredRecords = useMemo(() => {
    const query = search.trim().toLowerCase()
    const records = emailRecords.filter((record) => {
      if (query && !record.customerName.toLowerCase().includes(query) && !record.customerId.toLowerCase().includes(query) && !record.emailAddress.toLowerCase().includes(query)) return false
      if (emailStatus && record.emailStatus !== emailStatus) return false
      if (followUpStatus && record.followUpStatus !== followUpStatus) return false
      if (plugin && record.plugin !== plugin) return false
      if (platform && record.platform !== platform) return false
      if (targetPlatform && record.targetReviewPlatform !== targetPlatform) return false
      if (category && !record.eligibilityMatches.some((match) => match.category === category)) return false
      if (trigger && !record.eligibilityMatches.some((match) => match.trigger === trigger)) return false
      return true
    })
    return [...records].sort((a, b) => {
      const result = String(a[sort.key] ?? '').localeCompare(String(b[sort.key] ?? ''), undefined, { numeric: true })
      return sort.direction === 'asc' ? result : -result
    })
  }, [category, emailStatus, followUpStatus, platform, plugin, search, sort, targetPlatform, trigger])

  const draftedCount = emailRecords.filter((record) => record.emailStatus === 'Drafted').length
  const sentCount = emailRecords.filter((record) => record.emailStatus === 'Sent').length
  const pendingFollowUps = emailRecords.filter((record) => record.followUpStatus === 'Pending').length
  const shopifyEmailOnly = emailRecords.filter((record) => record.platform === 'Shopify' && record.deliveryApproach === 'Email only').length

  const clearFilters = () => {
    setSearch('')
    setEmailStatus('')
    setFollowUpStatus('')
    setPlugin('')
    setPlatform('')
    setTargetPlatform('')
    setCategory('')
    setTrigger('')
  }

  const changeCategory = (value) => {
    setCategory(value)
    if (trigger) {
      const valid = eligibilityTriggers.some((item) => item.category === value && item.trigger === trigger)
      if (value && !valid) setTrigger('')
    }
  }

  const changeSort = (key) => {
    setSort((current) => ({ key, direction: current.key === key && current.direction === 'asc' ? 'desc' : 'asc' }))
  }

  return (
    <div className="email-page">
      <div className="email-heading">
        <div>
          <h2>Email Management</h2>
          <p>Fictional review-request email records. No emails or follow-ups are sent.</p>
        </div>
        <span className="email-heading__count">{emailRecords.length} demo records</span>
      </div>

      <section className="email-summary" aria-label="Email management summary">
        <EmailSummaryCard icon={Mail} label="Demo email records" value={emailRecords.length} />
        <EmailSummaryCard icon={Clock3} label="Drafted" value={draftedCount} />
        <EmailSummaryCard icon={Send} label="Mock Sent" value={sentCount} />
        <EmailSummaryCard icon={Clock3} label="Follow-ups Pending" value={pendingFollowUps} />
        <EmailSummaryCard icon={Mail} label="Shopify email-only" value={shopifyEmailOnly} />
      </section>

      <section className="email-filters" aria-label="Email search and filters">
        <label className="email-search">
          <Search size={16} />
          <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search name, customer ID or email" />
        </label>
        <EmailSelect label="Email status" value={emailStatus} onChange={setEmailStatus} options={emailStatuses} />
        <EmailSelect label="Follow-up" value={followUpStatus} onChange={setFollowUpStatus} options={followUpStatuses} />
        <EmailSelect label="Plugin" value={plugin} onChange={setPlugin} options={plugins} />
        <EmailSelect label="Platform" value={platform} onChange={setPlatform} options={['Shopify', 'WooCommerce']} />
        <EmailSelect label="Review destination" value={targetPlatform} onChange={setTargetPlatform} options={['Shopify App Store', 'WordPress.org']} />
        <EmailSelect label="Category" value={category} onChange={changeCategory} options={eligibilityCategories} />
        <EmailSelect label="Trigger" value={trigger} onChange={setTrigger} options={availableTriggers.map((item) => item.trigger)} />
        <button className="email-filters__clear" type="button" onClick={clearFilters}><FilterX size={15} /> Clear</button>
      </section>

      <section className="email-table-panel">
        <div className="email-table-panel__header">
          <div><strong>Email records</strong><span>{filteredRecords.length} of {emailRecords.length} demo records shown</span></div>
        </div>
        <div className="email-table-scroll">
          <table className="email-table">
            <thead>
              <tr>
                <EmailSortHeader label="Customer" sortKey="customerName" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Customer ID" sortKey="customerId" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Email address" sortKey="emailAddress" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Plugin" sortKey="plugin" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Platform" sortKey="platform" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Review destination" sortKey="targetReviewPlatform" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Subject" sortKey="subject" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Email status" sortKey="emailStatus" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Follow-up" sortKey="followUpStatus" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Created" sortKey="createdDate" sort={sort} onSort={changeSort} />
                <EmailSortHeader label="Sent" sortKey="sentDate" sort={sort} onSort={changeSort} />
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredRecords.map((record) => (
                <tr key={record.id}>
                  <td><strong>{record.customerName}</strong></td>
                  <td className="email-table__id">{record.customerId}</td>
                  <td><span className="email-table__truncate" title={record.emailAddress}>{record.emailAddress}</span></td>
                  <td>{record.plugin}</td>
                  <td><span className="email-platform-badge">{record.platform}</span></td>
                  <td>{record.targetReviewPlatform}</td>
                  <td><span className="email-table__truncate" title={record.subject}>{record.subject}</span></td>
                  <td><span className={`email-status-badge email-status-badge--${record.emailStatus.toLowerCase()}`}>{record.emailStatus}</span></td>
                  <td><span className={`follow-up-badge follow-up-badge--${record.followUpStatus.toLowerCase().replace(' ', '-')}`}>{record.followUpStatus}</span></td>
                  <td>{record.createdDate}</td>
                  <td>{record.sentDate ?? 'Not sent'}</td>
                  <td>
                    <button className="email-table-action" type="button" onClick={() => setSelectedEmail(record)}><Eye size={14} /> Inspect</button>
                  </td>
                </tr>
              ))}
              {filteredRecords.length === 0 && (
                <tr><td className="email-table__empty" colSpan="12">No demo email records match the current filters.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {selectedEmail && <EmailDetailDrawer record={selectedEmail} onClose={() => setSelectedEmail(null)} />}
    </div>
  )
}

function EmailSummaryCard({ icon: Icon, label, value }) {
  return (
    <article className="email-summary-card">
      <div><Icon size={16} /></div>
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  )
}

function EmailSelect({ label, value, onChange, options }) {
  return (
    <label className="email-filter-control">
      <span>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">All</option>
        {options.map((option) => <option key={option} value={option}>{option}</option>)}
      </select>
    </label>
  )
}

function EmailSortHeader({ label, sortKey, sort, onSort }) {
  const active = sort.key === sortKey
  return <th><button type="button" onClick={() => onSort(sortKey)}>{label}<ArrowUpDown size={11} className={active ? 'sort-active' : ''} /></button></th>
}

function EmailDetailDrawer({ record, onClose }) {
  return (
    <div className="email-drawer-overlay" role="presentation" onMouseDown={onClose}>
      <aside className="email-drawer" role="dialog" aria-modal="true" aria-label={`Email for ${record.customerName}`} onMouseDown={(event) => event.stopPropagation()}>
        <div className="email-drawer__header">
          <div><span>Fictional demo email</span><h3>{record.customerName}</h3><small>{record.customerId}</small></div>
          <button type="button" aria-label="Close email" onClick={onClose}><X size={18} /></button>
        </div>
        <div className="email-drawer__recipient">
          <strong>{record.emailAddress}</strong>
          <span>{record.plugin} · {record.platform}</span>
          {record.platform === 'Shopify' && <p>Shopify review requests are email-only. No pop-ups or in-app prompts are used.</p>}
        </div>
        <section className="email-drawer__section">
          <h4>Review destination</h4>
          <p>{record.targetReviewPlatform}</p>
        </section>
        <section className="email-drawer__section">
          <h4>Eligibility association</h4>
          {record.eligibilityMatches.map((match) => (
            <div className="email-drawer__match" key={`${match.category}-${match.trigger}`}>
              <strong>{match.category}</strong>
              <p>{match.trigger}</p>
            </div>
          ))}
        </section>
        <section className="email-drawer__section">
          <h4>Subject</h4>
          <p className="email-drawer__subject">{record.subject}</p>
        </section>
        <section className="email-drawer__section">
          <h4>Complete demo email body</h4>
          <div className="email-drawer__body">{record.body}</div>
        </section>
        <section className="email-drawer__section email-drawer__status">
          <h4>Mock status and history</h4>
          <dl>
            <div><dt>Email status</dt><dd>{record.emailStatus}</dd></div>
            <div><dt>Follow-up status</dt><dd>{record.followUpStatus}</dd></div>
            <div><dt>Created/drafted</dt><dd>{record.draftDate}</dd></div>
            <div><dt>Mock sent date</dt><dd>{record.sentDate ?? 'Not sent'}</dd></div>
          </dl>
          <div className="email-drawer__history">
            {record.history.map((item) => <div key={`${item.date}-${item.event}`}><time>{item.date}</time><span>{item.event}</span></div>)}
          </div>
          <p className="email-drawer__notice">Fictional history only. No email was sent and no real follow-up activity occurred.</p>
        </section>
      </aside>
    </div>
  )
}

export default EmailManagementPage
