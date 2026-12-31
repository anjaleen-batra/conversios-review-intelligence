import { useMemo, useState } from 'react'
import { ArrowUpDown, Eye, FilterX, Inbox, Search, ShieldCheck, Star, X } from 'lucide-react'
import {
  analysisStatuses,
  incomingReviews,
  pluginPlatforms,
  plugins,
  reviewDestinations,
  reviewTopics,
  sentiments,
} from '../data/incomingReviewsMockData'

const requiresAttention = (review) => review.sentiment === 'Negative' || review.rating <= 2

function IncomingReviewsPage() {
  const [search, setSearch] = useState('')
  const [platform, setPlatform] = useState('')
  const [plugin, setPlugin] = useState('')
  const [destination, setDestination] = useState('')
  const [sentiment, setSentiment] = useState('')
  const [rating, setRating] = useState('')
  const [analysisStatus, setAnalysisStatus] = useState('')
  const [topic, setTopic] = useState('')
  const [sort, setSort] = useState({ key: 'reviewDate', direction: 'desc' })
  const [selectedReview, setSelectedReview] = useState(null)

  const filteredReviews = useMemo(() => {
    const query = search.trim().toLowerCase()
    const records = incomingReviews.filter((review) => {
      if (query) {
        const searchable = [review.customerName, review.id, review.plugin, review.title, review.text].join(' ').toLowerCase()
        if (!searchable.includes(query)) return false
      }
      if (platform && review.pluginPlatform !== platform) return false
      if (plugin && review.plugin !== plugin) return false
      if (destination && review.reviewDestination !== destination) return false
      if (sentiment && review.sentiment !== sentiment) return false
      if (rating && review.rating !== Number(rating)) return false
      if (analysisStatus && review.analysisStatus !== analysisStatus) return false
      if (topic && !review.topics.includes(topic)) return false
      return true
    })

    return [...records].sort((a, b) => {
      const result = String(a[sort.key] ?? '').localeCompare(String(b[sort.key] ?? ''), undefined, { numeric: true })
      return sort.direction === 'asc' ? result : -result
    })
  }, [analysisStatus, destination, platform, plugin, rating, search, sentiment, sort, topic])

  const positiveCount = incomingReviews.filter((review) => review.sentiment === 'Positive').length
  const neutralCount = incomingReviews.filter((review) => review.sentiment === 'Neutral').length
  const negativeCount = incomingReviews.filter((review) => review.sentiment === 'Negative').length
  const attentionCount = incomingReviews.filter(requiresAttention).length

  const clearFilters = () => {
    setSearch('')
    setPlatform('')
    setPlugin('')
    setDestination('')
    setSentiment('')
    setRating('')
    setAnalysisStatus('')
    setTopic('')
  }

  const changeSort = (key) => {
    setSort((current) => ({
      key,
      direction: current.key === key && current.direction === 'asc' ? 'desc' : 'asc',
    }))
  }

  return (
    <div className="reviews-page">
      <div className="reviews-heading">
        <div>
          <h2>Incoming Reviews</h2>
          <p>Fictional public-review records organized for demo review intelligence.</p>
        </div>
        <span className="reviews-heading__count">{incomingReviews.length} demo records</span>
      </div>

      <section className="review-intelligence-banner" aria-label="Review intelligence demo workflow">
        <div>
          <strong>Incoming public reviews</strong>
          <span>Fictional source records</span>
        </div>
        <span className="review-intelligence-banner__arrow">→</span>
        <div className="review-intelligence-banner__agent">
          <strong>Review Analysis Agent</strong>
          <span>Demo representation · proposed logical agent</span>
        </div>
        <span className="review-intelligence-banner__arrow">→</span>
        <div>
          <strong>Reply Management</strong>
          <span>Organized for a future human workflow</span>
        </div>
      </section>

      <section className="reviews-summary" aria-label="Incoming review summary">
        <ReviewSummaryCard label="Demo reviews" value={incomingReviews.length} tone="blue" />
        <ReviewSummaryCard label="Positive" value={positiveCount} tone="positive" />
        <ReviewSummaryCard label="Neutral" value={neutralCount} tone="neutral" />
        <ReviewSummaryCard label="Negative" value={negativeCount} tone="negative" />
        <ReviewSummaryCard label="Requires attention" value={attentionCount} tone="attention" />
      </section>

      <section className="sentiment-summary" aria-label="Fictional sentiment distribution">
        <div className="sentiment-summary__header">
          <strong>Sentiment distribution</strong>
          <span>Based on {incomingReviews.length} demo records</span>
        </div>
        <div className="sentiment-summary__bar">
          <span className="sentiment-summary__positive" style={{ width: `${(positiveCount / incomingReviews.length) * 100}%` }} />
          <span className="sentiment-summary__neutral" style={{ width: `${(neutralCount / incomingReviews.length) * 100}%` }} />
          <span className="sentiment-summary__negative" style={{ width: `${(negativeCount / incomingReviews.length) * 100}%` }} />
        </div>
        <div className="sentiment-summary__counts">
          <span>Positive <strong>{positiveCount}</strong></span>
          <span>Neutral <strong>{neutralCount}</strong></span>
          <span>Negative <strong>{negativeCount}</strong></span>
        </div>
      </section>

      <section className="reviews-filters" aria-label="Review search and filters">
        <label className="reviews-search">
          <Search size={16} />
          <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search customer, review ID, plugin or text" />
        </label>
        <ReviewSelect label="Plugin platform" value={platform} onChange={setPlatform} options={pluginPlatforms} />
        <ReviewSelect label="Plugin" value={plugin} onChange={setPlugin} options={plugins} />
        <ReviewSelect label="Destination" value={destination} onChange={setDestination} options={reviewDestinations} />
        <ReviewSelect label="Sentiment" value={sentiment} onChange={setSentiment} options={sentiments} />
        <ReviewSelect label="Rating" value={rating} onChange={setRating} options={['1', '2', '3', '4', '5']} />
        <ReviewSelect label="Analysis" value={analysisStatus} onChange={setAnalysisStatus} options={analysisStatuses} />
        <ReviewSelect label="Topic" value={topic} onChange={setTopic} options={reviewTopics} />
        <button className="reviews-filters__clear" type="button" onClick={clearFilters}>
          <FilterX size={15} /> Clear
        </button>
      </section>

      <section className="reviews-table-panel">
        <div className="reviews-table-panel__header">
          <div><strong>Incoming review records</strong><span>{filteredReviews.length} of {incomingReviews.length} demo records shown</span></div>
        </div>
        <div className="reviews-table-scroll">
          <table className="reviews-table">
            <thead>
              <tr>
                <ReviewSortHeader label="Review ID" sortKey="id" sort={sort} onSort={changeSort} />
                <ReviewSortHeader label="Customer" sortKey="customerName" sort={sort} onSort={changeSort} />
                <ReviewSortHeader label="Plugin" sortKey="plugin" sort={sort} onSort={changeSort} />
                <ReviewSortHeader label="Platform" sortKey="pluginPlatform" sort={sort} onSort={changeSort} />
                <ReviewSortHeader label="Destination" sortKey="reviewDestination" sort={sort} onSort={changeSort} />
                <ReviewSortHeader label="Rating" sortKey="rating" sort={sort} onSort={changeSort} />
                <ReviewSortHeader label="Review" sortKey="title" sort={sort} onSort={changeSort} />
                <ReviewSortHeader label="Sentiment" sortKey="sentiment" sort={sort} onSort={changeSort} />
                <th>Topics</th>
                <ReviewSortHeader label="Date" sortKey="reviewDate" sort={sort} onSort={changeSort} />
                <ReviewSortHeader label="Analysis" sortKey="analysisStatus" sort={sort} onSort={changeSort} />
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredReviews.map((review) => (
                <tr key={review.id}>
                  <td className="reviews-table__id">{review.id}</td>
                  <td><strong>{review.customerName}</strong></td>
                  <td>{review.plugin}</td>
                  <td><span className="reviews-platform-badge">{review.pluginPlatform}</span></td>
                  <td>{review.reviewDestination}</td>
                  <td><StarRating rating={review.rating} /></td>
                  <td><span className="reviews-table__truncate" title={review.title}>{review.title}</span></td>
                  <td><span className={`reviews-sentiment reviews-sentiment--${review.sentiment.toLowerCase()}`}>{review.sentiment}</span></td>
                  <td>
                    <div className="reviews-topic-preview">
                      {review.topics.slice(0, 2).map((item) => <span key={item}>{item}</span>)}
                      {review.topics.length > 2 && <small>+{review.topics.length - 2}</small>}
                    </div>
                  </td>
                  <td>{review.reviewDate}</td>
                  <td><span className={`analysis-badge analysis-badge--${review.analysisStatus.toLowerCase().replaceAll(' ', '-')}`}>{review.analysisStatus}</span></td>
                  <td>
                    <button className="reviews-table-action" type="button" onClick={() => setSelectedReview(review)}><Eye size={14} /> Inspect</button>
                  </td>
                </tr>
              ))}
              {filteredReviews.length === 0 && (
                <tr><td className="reviews-table__empty" colSpan="12">No demo reviews match the current filters.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {selectedReview && <ReviewDetailDrawer review={selectedReview} onClose={() => setSelectedReview(null)} />}
    </div>
  )
}

function ReviewSummaryCard({ label, value, tone }) {
  return (
    <article className="reviews-summary-card">
      <span>{label}</span>
      <strong className={`reviews-summary-card__value--${tone}`}>{value}</strong>
    </article>
  )
}

function ReviewSelect({ label, value, onChange, options }) {
  return (
    <label className="reviews-filter-control">
      <span>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">All</option>
        {options.map((option) => <option key={option} value={option}>{option}</option>)}
      </select>
    </label>
  )
}

function ReviewSortHeader({ label, sortKey, sort, onSort }) {
  const active = sort.key === sortKey
  return <th><button type="button" onClick={() => onSort(sortKey)}>{label}<ArrowUpDown size={11} className={active ? 'sort-active' : ''} /></button></th>
}

function StarRating({ rating }) {
  return (
    <div className="reviews-stars" aria-label={`${rating} out of 5 stars`}>
      {[1, 2, 3, 4, 5].map((star) => (
        <Star key={star} size={12} fill={star <= rating ? 'currentColor' : 'none'} />
      ))}
      <small>{rating}</small>
    </div>
  )
}

function ReviewDetailDrawer({ review, onClose }) {
  return (
    <div className="reviews-drawer-overlay" role="presentation" onMouseDown={onClose}>
      <aside className="reviews-drawer" role="dialog" aria-modal="true" aria-label={`Fictional review ${review.id}`} onMouseDown={(event) => event.stopPropagation()}>
        <div className="reviews-drawer__header">
          <div><span>Fictional demo review</span><h3>{review.customerName}</h3><small>{review.id}</small></div>
          <button type="button" aria-label="Close review" onClick={onClose}><X size={18} /></button>
        </div>
        <div className="reviews-drawer__context">
          <strong>{review.plugin}</strong>
          <span>{review.pluginPlatform} · {review.reviewDestination}</span>
        </div>
        <section className="reviews-drawer__section">
          <h4>Review</h4>
          <StarRating rating={review.rating} />
          <h5>{review.title}</h5>
          <p className="reviews-drawer__text">{review.text}</p>
        </section>
        <section className="reviews-drawer__section">
          <h4>Fictional demo analysis</h4>
          <dl>
            <div><dt>Sentiment</dt><dd><span className={`reviews-sentiment reviews-sentiment--${review.sentiment.toLowerCase()}`}>{review.sentiment}</span></dd></div>
            <div><dt>Analysis status</dt><dd>{review.analysisStatus}</dd></div>
            <div><dt>Review date</dt><dd>{review.reviewDate}</dd></div>
            <div><dt>Attention</dt><dd>{requiresAttention(review) ? 'Requires attention' : 'No attention flag'}</dd></div>
          </dl>
          <div className="reviews-drawer__topics">
            {review.topics.map((item) => <span key={item}>{item}</span>)}
          </div>
          <p>{review.analysisSummary}</p>
        </section>
        <section className="reviews-drawer__workflow">
          <ShieldCheck size={16} />
          <div>
            <strong>Review Analysis Agent — demo representation</strong>
            <p>This proposed logical agent organizes fictional reviews for the team. No platform integration or live retrieval is connected.</p>
          </div>
        </section>
        {review.analysisStatus === 'Ready for Reply Management' && (
          <p className="reviews-drawer__handoff">Prepared for a future Reply Management workflow. No reply controls are available in this phase.</p>
        )}
      </aside>
    </div>
  )
}

export default IncomingReviewsPage
