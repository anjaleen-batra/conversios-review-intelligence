import { useState } from 'react'
import {
  Activity,
  CheckCircle2,
  Clock3,
  Eye,
  FileText,
  Inbox,
  Send,
  ShieldCheck,
  Star,
  UserPlus,
  UsersRound,
  X,
} from 'lucide-react'
import {
  overviewMetrics,
  recentActivity,
  recentReviews,
  repliesAwaitingApproval,
  requestSummary,
  sentimentSummary,
} from '../data/overviewMockData'

const kpis = [
  { key: 'eligibleCustomers', label: 'Total Eligible Customers', icon: UsersRound, tone: 'blue' },
  { key: 'requestsDrafted', label: 'Review Requests Drafted', icon: FileText, tone: 'violet' },
  { key: 'requestsSent', label: 'Review Requests Sent', icon: Send, tone: 'green' },
  { key: 'followUpsPending', label: 'Follow-ups Pending', icon: Clock3, tone: 'amber' },
  { key: 'incomingReviews', label: 'Incoming Reviews', icon: Inbox, tone: 'cyan' },
  { key: 'repliesAwaitingApproval', label: 'Replies Awaiting Human Approval', icon: CheckCircle2, tone: 'coral' },
]

function OverviewPage() {
  const [selectedReply, setSelectedReply] = useState(null)
  const totalSentiment = sentimentSummary.reduce((total, item) => total + item.count, 0)

  return (
    <div className="overview-page">
      <div className="overview-heading">
        <div>
          <h2>Overview</h2>
          <p>Sample review-management activity across the demo workspace.</p>
        </div>
        <span className="overview-heading__label">Demo snapshot</span>
      </div>

      <section className="kpi-grid" aria-label="Overview metrics">
        {kpis.map((kpi) => {
          const Icon = kpi.icon
          return (
            <article className="kpi-card" key={kpi.key}>
              <div className={`kpi-card__icon kpi-card__icon--${kpi.tone}`}>
                <Icon size={18} strokeWidth={1.8} />
              </div>
              <div className="kpi-card__copy">
                <strong>{overviewMetrics[kpi.key]}</strong>
                <span>{kpi.label}</span>
              </div>
            </article>
          )
        })}
      </section>

      <section className="overview-grid overview-grid--top">
        <article className="panel sentiment-panel">
          <PanelHeader title="Review Sentiment" subtitle="24 sample incoming reviews" />
          <div className="sentiment-bar" aria-label="Sentiment distribution">
            {sentimentSummary.map((item) => (
              <span
                key={item.label}
                className={`sentiment-bar__segment sentiment-bar__segment--${item.tone}`}
                style={{ width: `${(item.count / totalSentiment) * 100}%` }}
              />
            ))}
          </div>
          <div className="sentiment-list">
            {sentimentSummary.map((item) => (
              <div className="sentiment-list__item" key={item.label}>
                <span className={`sentiment-list__dot sentiment-list__dot--${item.tone}`} />
                <span>{item.label}</span>
                <strong>{item.count}</strong>
                <small>{Math.round((item.count / totalSentiment) * 100)}%</small>
              </div>
            ))}
          </div>
        </article>

        <article className="panel request-summary-panel">
          <PanelHeader title="Review Request Summary" subtitle="Current sample request states" />
          <div className="request-summary">
            {requestSummary.map((item) => (
              <div className="request-summary__item" key={item.label}>
                <div>
                  <span className={`request-summary__dot request-summary__dot--${item.tone}`} />
                  <span>{item.label}</span>
                </div>
                <strong>{item.count}</strong>
              </div>
            ))}
          </div>
          <div className="request-summary__total">
            <span>Total requests represented</span>
            <strong>{requestSummary.reduce((total, item) => total + item.count, 0)}</strong>
          </div>
        </article>

        <article className="panel activity-panel">
          <PanelHeader title="Recent Activity" subtitle="Latest fictional workspace events" />
          <div className="activity-list">
            {recentActivity.map((activity) => (
              <div className="activity-list__item" key={activity.id}>
                <span className="activity-list__icon">
                  {activity.id === 'activity-1' ? <UserPlus size={15} /> :
                    activity.id === 'activity-2' ? <FileText size={15} /> :
                      activity.id === 'activity-3' ? <Inbox size={15} /> : <CheckCircle2 size={15} />}
                </span>
                <div>
                  <strong>{activity.text}</strong>
                  <span>{activity.detail}</span>
                </div>
                <time>{activity.time}</time>
              </div>
            ))}
          </div>
        </article>
      </section>

      <section className="overview-grid overview-grid--bottom">
        <article className="panel approvals-panel">
          <PanelHeader title="Replies Awaiting Approval" subtitle="Local mock drafts only" />
          <div className="approval-list">
            {repliesAwaitingApproval.map((reply) => (
              <div className="approval-list__item" key={reply.id}>
                <div className="approval-list__main">
                  <strong>{reply.reviewer}</strong>
                  <span>{reply.plugin}</span>
                  <p>{reply.preview}</p>
                </div>
                <time>{reply.date}</time>
                <button type="button" onClick={() => setSelectedReply(reply)}>
                  <Eye size={15} />
                  Inspect
                </button>
              </div>
            ))}
          </div>
        </article>

        <article className="panel recent-reviews-panel">
          <PanelHeader title="Recent Incoming Reviews" subtitle="Sample public-review previews" />
          <div className="reviews-preview">
            {recentReviews.map((review) => (
              <div className="reviews-preview__item" key={review.id}>
                <div className="reviews-preview__reviewer">
                  <strong>{review.reviewer}</strong>
                  <span>{review.plugin} · {review.platform}</span>
                </div>
                <div className="reviews-preview__rating" aria-label={`${review.rating} out of 5 stars`}>
                  {[1, 2, 3, 4, 5].map((star) => (
                    <Star
                      key={star}
                      size={13}
                      fill={star <= review.rating ? 'currentColor' : 'none'}
                    />
                  ))}
                </div>
                <span className={`sentiment-badge sentiment-badge--${review.sentiment.toLowerCase()}`}>
                  {review.sentiment}
                </span>
                <time>{review.date}</time>
              </div>
            ))}
          </div>
        </article>
      </section>

      {selectedReply && (
        <div className="draft-overlay" role="presentation" onMouseDown={() => setSelectedReply(null)}>
          <aside
            className="draft-drawer"
            role="dialog"
            aria-modal="true"
            aria-label="Mock reply draft"
            onMouseDown={(event) => event.stopPropagation()}
          >
            <div className="draft-drawer__header">
              <div>
                <span>Demo reply draft</span>
                <h3>{selectedReply.reviewer}</h3>
              </div>
              <button type="button" aria-label="Close draft" onClick={() => setSelectedReply(null)}>
                <X size={18} />
              </button>
            </div>
            <p className="draft-drawer__plugin">{selectedReply.plugin}</p>
            <div className="draft-drawer__content">
              {selectedReply.preview}
              {' Thank you for taking the time to share this feedback with our team.'}
            </div>
            <div className="draft-drawer__notice">
              <ShieldCheck size={16} />
              Local mock approval only. Public publishing is unavailable.
            </div>
          </aside>
        </div>
      )}
    </div>
  )
}

function PanelHeader({ title, subtitle }) {
  return (
    <header className="panel__header">
      <div>
        <h3>{title}</h3>
        <p>{subtitle}</p>
      </div>
      <Activity size={17} />
    </header>
  )
}

export default OverviewPage
