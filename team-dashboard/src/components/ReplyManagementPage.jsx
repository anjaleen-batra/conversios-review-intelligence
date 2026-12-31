import { useMemo, useState } from 'react'
import { ArrowUpDown, Check, Eye, FilterX, Search, X } from 'lucide-react'
import {
  publishingStatuses,
  replyRecords as initialReplyRecords,
  replyStatuses,
} from '../data/replyManagementMockData'
import { plugins, pluginPlatforms, reviewDestinations, sentiments } from '../data/incomingReviewsMockData'

const requiresAttention = (record) => record.sentiment === 'Negative' || record.rating <= 2

function ReplyManagementPage() {
  const [records, setRecords] = useState(initialReplyRecords)
  const [selectedId, setSelectedId] = useState(null)
  const [search, setSearch] = useState('')
  const [plugin, setPlugin] = useState('')
  const [platform, setPlatform] = useState('')
  const [destination, setDestination] = useState('')
  const [sentiment, setSentiment] = useState('')
  const [replyStatus, setReplyStatus] = useState('')
  const [publishingStatus, setPublishingStatus] = useState('')
  const [rating, setRating] = useState('')
  const [sort, setSort] = useState({ key: 'updatedDate', direction: 'desc' })

  const filteredRecords = useMemo(() => {
    const query = search.trim().toLowerCase()
    const filtered = records.filter((record) => {
      if (query) {
        const searchable = [
          record.customerName, record.reviewId, record.plugin, record.reviewTitle,
          record.reviewText, record.replyDraft,
        ].join(' ').toLowerCase()
        if (!searchable.includes(query)) return false
      }
      if (plugin && record.plugin !== plugin) return false
      if (platform && record.pluginPlatform !== platform) return false
      if (destination && record.reviewDestination !== destination) return false
      if (sentiment && record.sentiment !== sentiment) return false
      if (replyStatus && record.replyStatus !== replyStatus) return false
      if (publishingStatus && record.publishingStatus !== publishingStatus) return false
      if (rating && record.rating !== Number(rating)) return false
      return true
    })
    return [...filtered].sort((a, b) => {
      const result = String(a[sort.key] ?? '').localeCompare(String(b[sort.key] ?? ''), undefined, { numeric: true })
      return sort.direction === 'asc' ? result : -result
    })
  }, [destination, platform, plugin, publishingStatus, rating, records, replyStatus, search, sentiment, sort])

  const counts = {
    total: records.length,
    pending: records.filter((record) => record.replyStatus === 'Pending approval').length,
    approved: records.filter((record) => record.replyStatus === 'Approved').length,
    rejected: records.filter((record) => record.replyStatus === 'Rejected').length,
    published: records.filter((record) => record.replyStatus === 'Published (mock only)').length,
  }

  const clearFilters = () => {
    setSearch('')
    setPlugin('')
    setPlatform('')
    setDestination('')
    setSentiment('')
    setReplyStatus('')
    setPublishingStatus('')
    setRating('')
  }

  const changeSort = (key) => {
    setSort((current) => ({
      key,
      direction: current.key === key && current.direction === 'asc' ? 'desc' : 'asc',
    }))
  }

  const updateRecord = (id, updater) => {
    setRecords((current) => current.map((record) => record.id === id ? updater(record) : record))
  }

  const selectedRecord = records.find((record) => record.id === selectedId) ?? null

  return (
    <div className="reply-page">
      <div className="reply-heading">
        <div>
          <h2>Reply Management</h2>
          <p>Fictional incoming-review reply drafts with human approval states.</p>
        </div>
        <span className="reply-heading__count">Demo data · no public replies</span>
      </div>

      <section className="reply-workflow" aria-label="Independent incoming-review reply workflow">
        <div><strong>Incoming public review</strong><span>Fictional source record</span></div>
        <b>→</b>
        <div className="reply-workflow__agent"><strong>Review Analysis Agent</strong><span>Demo representation</span></div>
        <b>→</b>
        <div className="reply-workflow__agent"><strong>Reply Agent</strong><span>Demo representation</span></div>
        <b>→</b>
        <div><strong>Human Approval</strong><span>Workflow stage</span></div>
        <b>→</b>
        <div><strong>Reply Publishing</strong><span>Demo stage only</span></div>
      </section>

      <section className="reply-summary" aria-label="Reply management summary">
        <ReplySummaryCard label="Total reply drafts" value={counts.total} />
        <ReplySummaryCard label="Pending approval" value={counts.pending} />
        <ReplySummaryCard label="Approved" value={counts.approved} />
        <ReplySummaryCard label="Rejected" value={counts.rejected} />
        <ReplySummaryCard label="Published (mock only)" value={counts.published} />
      </section>

      <section className="reply-filters" aria-label="Reply search and filters">
        <label className="reply-search">
          <Search size={16} />
          <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search customer, review, plugin or draft" />
        </label>
        <ReplySelect label="Plugin" value={plugin} onChange={setPlugin} options={plugins} />
        <ReplySelect label="Platform" value={platform} onChange={setPlatform} options={pluginPlatforms} />
        <ReplySelect label="Destination" value={destination} onChange={setDestination} options={reviewDestinations} />
        <ReplySelect label="Sentiment" value={sentiment} onChange={setSentiment} options={sentiments} />
        <ReplySelect label="Reply status" value={replyStatus} onChange={setReplyStatus} options={replyStatuses} />
        <ReplySelect label="Publishing" value={publishingStatus} onChange={setPublishingStatus} options={publishingStatuses} />
        <ReplySelect label="Rating" value={rating} onChange={setRating} options={['1', '2', '3', '4', '5']} />
        <button className="reply-filters__clear" type="button" onClick={clearFilters}><FilterX size={15} /> Clear</button>
      </section>

      <section className="reply-table-panel">
        <div className="reply-table-panel__header">
          <div><strong>Reply records</strong><span>{filteredRecords.length} of {records.length} demo records shown</span></div>
        </div>
        <div className="reply-table-scroll">
          <table className="reply-table">
            <thead>
              <tr>
                <ReplySortHeader label="Review ID" sortKey="reviewId" sort={sort} onSort={changeSort} />
                <ReplySortHeader label="Customer" sortKey="customerName" sort={sort} onSort={changeSort} />
                <th>Plugin</th>
                <th>Platform</th>
                <th>Destination</th>
                <ReplySortHeader label="Rating" sortKey="rating" sort={sort} onSort={changeSort} />
                <th>Sentiment</th>
                <ReplySortHeader label="Reply status" sortKey="replyStatus" sort={sort} onSort={changeSort} />
                <ReplySortHeader label="Publishing" sortKey="publishingStatus" sort={sort} onSort={changeSort} />
                <ReplySortHeader label="Last updated" sortKey="updatedDate" sort={sort} onSort={changeSort} />
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredRecords.map((record) => (
                <tr key={record.id}>
                  <td className="reply-table__id">{record.reviewId}</td>
                  <td><strong>{record.customerName}</strong></td>
                  <td>{record.plugin}</td>
                  <td><span className="reply-platform-badge">{record.pluginPlatform}</span></td>
                  <td>{record.reviewDestination}</td>
                  <td>{record.rating} / 5</td>
                  <td><span className={`reply-sentiment reply-sentiment--${record.sentiment.toLowerCase()}`}>{record.sentiment}</span></td>
                  <td><span className={`reply-status reply-status--${record.replyStatus.toLowerCase().replaceAll(' ', '-').replaceAll('(', '').replaceAll(')', '')}`}>{record.replyStatus}</span></td>
                  <td><span className={`publishing-status publishing-status--${record.publishingStatus.toLowerCase().replaceAll(' ', '-').replaceAll('(', '').replaceAll(')', '')}`}>{record.publishingStatus}</span></td>
                  <td>{record.updatedDate}</td>
                  <td><button className="reply-table-action" type="button" onClick={() => setSelectedId(record.id)}><Eye size={14} /> Inspect</button></td>
                </tr>
              ))}
              {filteredRecords.length === 0 && (
                <tr><td className="reply-table__empty" colSpan="11">No demo reply records match the current filters.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {selectedRecord && (
        <ReplyDetailDrawer
          record={selectedRecord}
          onClose={() => setSelectedId(null)}
          onUpdate={updateRecord}
        />
      )}
    </div>
  )
}

function ReplySummaryCard({ label, value }) {
  return (
    <article className="reply-summary-card">
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  )
}

function ReplySelect({ label, value, onChange, options }) {
  return (
    <label className="reply-filter-control">
      <span>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">All</option>
        {options.map((option) => <option key={option} value={option}>{option}</option>)}
      </select>
    </label>
  )
}

function ReplySortHeader({ label, sortKey, sort, onSort }) {
  const active = sort.key === sortKey
  return <th><button type="button" onClick={() => onSort(sortKey)}>{label}<ArrowUpDown size={11} className={active ? 'sort-active' : ''} /></button></th>
}

function ReplyDetailDrawer({ record, onClose, onUpdate }) {
  const [editing, setEditing] = useState(false)
  const [draftText, setDraftText] = useState(record.replyDraft)

  const saveEdit = () => {
    const wasApproved = record.replyStatus === 'Approved'
    onUpdate(record.id, (current) => ({
      ...current,
      replyDraft: draftText,
      replyStatus: wasApproved ? 'Pending approval' : 'Pending approval',
      publishingStatus: 'Not published',
      updatedDate: '2026-12-22',
      approver: null,
      rejectedBy: null,
      history: [
        ...current.history,
        {
          date: '2026-12-22',
          event: wasApproved
            ? 'Fictional draft edited; previous approval invalidated and reapproval is required'
            : 'Fictional draft edited',
          actor: 'Demo Reviewer',
        },
      ],
    }))
    setEditing(false)
  }

  const approve = () => {
    onUpdate(record.id, (current) => ({
      ...current,
      replyStatus: 'Approved',
      publishingStatus: 'Not published',
      approver: 'Demo Approver — Priya Shah',
      rejectedBy: null,
      updatedDate: '2026-12-22',
      history: [...current.history, { date: '2026-12-22', event: 'Fictional reply approved', actor: 'Demo Approver — Priya Shah' }],
    }))
  }

  const reject = () => {
    onUpdate(record.id, (current) => ({
      ...current,
      replyStatus: 'Rejected',
      publishingStatus: 'Not published',
      approver: null,
      rejectedBy: 'Demo Approver — Rahul Mehta',
      updatedDate: '2026-12-22',
      history: [...current.history, { date: '2026-12-22', event: 'Fictional reply rejected', actor: 'Demo Approver — Rahul Mehta' }],
    }))
  }

  const publishMock = () => {
    if (record.replyStatus !== 'Approved') return
    onUpdate(record.id, (current) => ({
      ...current,
      replyStatus: 'Published (mock only)',
      publishingStatus: 'Published (mock only)',
      updatedDate: '2026-12-22',
      history: [...current.history, { date: '2026-12-22', event: 'Fictional mock publishing completed', actor: 'Demo Publishing Stage' }],
    }))
  }

  return (
    <div className="reply-drawer-overlay" role="presentation" onMouseDown={onClose}>
      <aside className="reply-drawer" role="dialog" aria-modal="true" aria-label={`Reply for ${record.reviewId}`} onMouseDown={(event) => event.stopPropagation()}>
        <div className="reply-drawer__header">
          <div><span>Fictional reply draft</span><h3>{record.customerName}</h3><small>{record.reviewId} · {record.id}</small></div>
          <button type="button" aria-label="Close reply" onClick={onClose}><X size={18} /></button>
        </div>

        <section className="reply-drawer__section">
          <h4>Original review</h4>
          <div className="reply-drawer__context"><strong>{record.plugin}</strong><span>{record.pluginPlatform} · {record.reviewDestination}</span></div>
          <dl>
            <div><dt>Rating</dt><dd>{record.rating} / 5</dd></div>
            <div><dt>Sentiment</dt><dd>{record.sentiment}</dd></div>
            <div><dt>Review date</dt><dd>{record.reviewDate}</dd></div>
          </dl>
          <h5>{record.reviewTitle}</h5>
          <p className="reply-drawer__review-text">{record.reviewText}</p>
          <div className="reply-drawer__topics">{record.topics.map((topic) => <span key={topic}>{topic}</span>)}</div>
        </section>

        <section className="reply-drawer__section">
          <h4>Reply draft</h4>
          {editing ? (
            <textarea value={draftText} onChange={(event) => setDraftText(event.target.value)} />
          ) : (
            <div className="reply-drawer__draft">{record.replyDraft}</div>
          )}
          <dl>
            <div><dt>Reply status</dt><dd>{record.replyStatus}</dd></div>
            <div><dt>Publishing status</dt><dd>{record.publishingStatus}</dd></div>
            <div><dt>Created</dt><dd>{record.createdDate}</dd></div>
            <div><dt>Updated</dt><dd>{record.updatedDate}</dd></div>
          </dl>
        </section>

        <section className="reply-drawer__section">
          <h4>Human approval</h4>
          {record.approver && <p><strong>Fictional approver:</strong> {record.approver}</p>}
          {record.rejectedBy && <p><strong>Fictional rejection by:</strong> {record.rejectedBy}</p>}
          {record.replyStatus === 'Pending approval' && (
            <div className="reply-drawer__actions">
              {editing ? (
                <>
                  <button type="button" onClick={saveEdit}><Check size={15} /> Save edit</button>
                  <button type="button" onClick={() => { setDraftText(record.replyDraft); setEditing(false) }}>Cancel</button>
                </>
              ) : (
                <>
                  <button type="button" onClick={approve}>Approve reply</button>
                  <button type="button" onClick={reject}>Reject reply</button>
                  <button type="button" onClick={() => setEditing(true)}>Edit draft</button>
                </>
              )}
            </div>
          )}
          {record.replyStatus === 'Approved' && (
            <div className="reply-drawer__actions">
              {editing ? (
                <>
                  <button type="button" onClick={saveEdit}><Check size={15} /> Save edit</button>
                  <button type="button" onClick={() => { setDraftText(record.replyDraft); setEditing(false) }}>Cancel</button>
                </>
              ) : (
                <>
                  <button type="button" onClick={() => setEditing(true)}>Edit draft</button>
                  <button type="button" onClick={publishMock}>Mark Published (mock only)</button>
                </>
              )}
              <p className="reply-drawer__demo-notice">This is a frontend-only demo state change. No reply will be posted publicly.</p>
            </div>
          )}
          {record.replyStatus === 'Rejected' && <p className="reply-drawer__read-only">Fictional rejected draft. No edit or publishing actions are available.</p>}
          {record.replyStatus === 'Published (mock only)' && <p className="reply-drawer__read-only">Fictional mock publishing state. No further approval or publishing actions are available.</p>}
        </section>

        <section className="reply-drawer__section">
          <h4>Fictional history</h4>
          <div className="reply-drawer__history">
            {record.history.map((item) => (
              <div key={`${item.date}-${item.event}`}><time>{item.date}</time><span>{item.event}</span><small>{item.actor}</small></div>
            ))}
          </div>
        </section>
      </aside>
    </div>
  )
}

export default ReplyManagementPage
