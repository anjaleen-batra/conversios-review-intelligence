import { useMemo, useState } from 'react'
import { ArrowUpDown, Eye, FilterX, Search, UserRound, X } from 'lucide-react'
import {
  eligibleCustomers,
  eligibilityCategories,
  eligibilityTriggers,
} from '../data/eligibleCustomersMockData'

const requestStatuses = ['Not started', 'Drafted', 'Sent']

function EligibleCustomersPage() {
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [trigger, setTrigger] = useState('')
  const [plugin, setPlugin] = useState('')
  const [platform, setPlatform] = useState('')
  const [eligibilityStatus, setEligibilityStatus] = useState('')
  const [requestStatus, setRequestStatus] = useState('')
  const [sort, setSort] = useState({ key: 'name', direction: 'asc' })
  const [selectedCustomer, setSelectedCustomer] = useState(null)

  const plugins = useMemo(
    () => [...new Set(eligibleCustomers.map((customer) => customer.plugin))].sort(),
    [],
  )

  const availableTriggers = category
    ? eligibilityTriggers.filter((item) => item.category === category)
    : eligibilityTriggers

  const filteredCustomers = useMemo(() => {
    const query = search.trim().toLowerCase()
    const filtered = eligibleCustomers.filter((customer) => {
      if (query && !customer.name.toLowerCase().includes(query) && !customer.id.toLowerCase().includes(query)) return false
      if (category && !customer.matches.some((match) => match.category === category)) return false
      if (trigger && !customer.matches.some((match) => match.trigger === trigger)) return false
      if (plugin && customer.plugin !== plugin) return false
      if (platform && customer.platform !== platform) return false
      if (eligibilityStatus && customer.eligibilityStatus !== eligibilityStatus) return false
      if (requestStatus && customer.requestStatus !== requestStatus) return false
      return true
    })

    return [...filtered].sort((a, b) => {
      let aValue = a[sort.key] ?? ''
      let bValue = b[sort.key] ?? ''
      if (sort.key === 'primaryCategory') {
        aValue = a.matches[a.primaryMatch]?.category ?? ''
        bValue = b.matches[b.primaryMatch]?.category ?? ''
      }
      if (sort.key === 'primaryTrigger') {
        aValue = a.matches[a.primaryMatch]?.trigger ?? ''
        bValue = b.matches[b.primaryMatch]?.trigger ?? ''
      }
      const result = String(aValue).localeCompare(String(bValue), undefined, { numeric: true })
      return sort.direction === 'asc' ? result : -result
    })
  }, [category, eligibilityStatus, platform, plugin, requestStatus, search, sort, trigger])

  const eligibleCount = eligibleCustomers.filter((customer) => customer.eligibilityStatus === 'Eligible').length
  const ineligibleCount = eligibleCustomers.length - eligibleCount
  const draftedCount = eligibleCustomers.filter((customer) => customer.requestStatus === 'Drafted').length
  const sentCount = eligibleCustomers.filter((customer) => customer.requestStatus === 'Sent').length

  const clearFilters = () => {
    setSearch('')
    setCategory('')
    setTrigger('')
    setPlugin('')
    setPlatform('')
    setEligibilityStatus('')
    setRequestStatus('')
  }

  const changeCategory = (value) => {
    setCategory(value)
    if (trigger) {
      const triggerBelongsToCategory = eligibilityTriggers.some(
        (item) => item.category === value && item.trigger === trigger,
      )
      if (value && !triggerBelongsToCategory) setTrigger('')
    }
  }

  const changeSort = (key) => {
    setSort((current) => ({
      key,
      direction: current.key === key && current.direction === 'asc' ? 'desc' : 'asc',
    }))
  }

  return (
    <div className="eligible-page">
      <div className="eligible-heading">
        <div>
          <h2>Eligible Customers</h2>
          <p>Fictional sample records for review-request eligibility review.</p>
        </div>
        <span className="eligible-heading__count">{eligibleCustomers.length} sample records</span>
      </div>

      <section className="eligible-summary" aria-label="Eligible customer sample summary">
        <SummaryCard label="Sample records" value={eligibleCustomers.length} />
        <SummaryCard label="Eligible" value={eligibleCount} />
        <SummaryCard label="Ineligible" value={ineligibleCount} />
        <SummaryCard label="Drafted" value={draftedCount} />
        <SummaryCard label="Sent" value={sentCount} />
      </section>

      <section className="eligible-filters" aria-label="Customer search and filters">
        <label className="eligible-search">
          <Search size={16} />
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search name or customer ID"
          />
        </label>
        <SelectControl label="Category" value={category} onChange={changeCategory} options={eligibilityCategories} />
        <SelectControl
          label="Trigger"
          value={trigger}
          onChange={setTrigger}
          options={availableTriggers.map((item) => item.trigger)}
        />
        <SelectControl label="Plugin" value={plugin} onChange={setPlugin} options={plugins} />
        <SelectControl label="Platform" value={platform} onChange={setPlatform} options={['Shopify', 'WooCommerce']} />
        <SelectControl label="Eligibility" value={eligibilityStatus} onChange={setEligibilityStatus} options={['Eligible', 'Ineligible']} />
        <SelectControl label="Request" value={requestStatus} onChange={setRequestStatus} options={requestStatuses} />
        <button className="eligible-filters__clear" type="button" onClick={clearFilters}>
          <FilterX size={15} />
          Clear
        </button>
      </section>

      <section className="eligible-table-panel">
        <div className="eligible-table-panel__header">
          <div>
            <strong>Customer records</strong>
            <span>{filteredCustomers.length} of {eligibleCustomers.length} sample records shown</span>
          </div>
        </div>
        <div className="eligible-table-scroll">
          <table className="eligible-table">
            <thead>
              <tr>
                <SortHeader label="Customer name" sortKey="name" sort={sort} onSort={changeSort} />
                <SortHeader label="Customer ID" sortKey="id" sort={sort} onSort={changeSort} />
                <SortHeader label="Plugin" sortKey="plugin" sort={sort} onSort={changeSort} />
                <SortHeader label="Platform" sortKey="platform" sort={sort} onSort={changeSort} />
                <SortHeader label="Eligibility category" sortKey="primaryCategory" sort={sort} onSort={changeSort} />
                <SortHeader label="Matched trigger" sortKey="primaryTrigger" sort={sort} onSort={changeSort} />
                <SortHeader label="Eligibility status" sortKey="eligibilityStatus" sort={sort} onSort={changeSort} />
                <SortHeader label="Review-request status" sortKey="requestStatus" sort={sort} onSort={changeSort} />
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredCustomers.map((customer) => {
                const primaryMatch = customer.matches[customer.primaryMatch]
                return (
                  <tr key={customer.id}>
                    <td><strong>{customer.name}</strong></td>
                    <td className="eligible-table__id">{customer.id}</td>
                    <td>{customer.plugin}</td>
                    <td><span className="platform-badge">{customer.platform}</span></td>
                    <td>{primaryMatch?.category ?? 'No approved trigger matched'}</td>
                    <td>
                      <span className="trigger-text" title={primaryMatch?.trigger ?? 'No approved trigger matched'}>
                        {primaryMatch?.trigger ?? 'No approved trigger matched'}
                      </span>
                    </td>
                    <td>
                      <span className={`status-badge status-badge--${customer.eligibilityStatus.toLowerCase()}`}>
                        {customer.eligibilityStatus}
                      </span>
                    </td>
                    <td>
                      <span className={`request-badge request-badge--${customer.requestStatus.toLowerCase().replace(' ', '-')}`}>
                        {customer.requestStatus}
                      </span>
                    </td>
                    <td>
                      <button className="table-action" type="button" onClick={() => setSelectedCustomer(customer)}>
                        <Eye size={14} />
                        View
                      </button>
                    </td>
                  </tr>
                )
              })}
              {filteredCustomers.length === 0 && (
                <tr>
                  <td className="eligible-table__empty" colSpan="9">No sample records match the current filters.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {selectedCustomer && (
        <CustomerDetailDrawer customer={selectedCustomer} onClose={() => setSelectedCustomer(null)} />
      )}
    </div>
  )
}

function SummaryCard({ label, value }) {
  return (
    <article className="eligible-summary-card">
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  )
}

function SelectControl({ label, value, onChange, options }) {
  return (
    <label className="eligible-filter-control">
      <span>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">All</option>
        {options.map((option) => <option key={option} value={option}>{option}</option>)}
      </select>
    </label>
  )
}

function SortHeader({ label, sortKey, sort, onSort }) {
  const active = sort.key === sortKey
  return (
    <th>
      <button type="button" onClick={() => onSort(sortKey)}>
        {label}
        <ArrowUpDown size={11} className={active ? 'sort-active' : ''} />
      </button>
    </th>
  )
}

function CustomerDetailDrawer({ customer, onClose }) {
  const primaryMatch = customer.matches[customer.primaryMatch]
  return (
    <div className="eligible-drawer-overlay" role="presentation" onMouseDown={onClose}>
      <aside
        className="eligible-drawer"
        role="dialog"
        aria-modal="true"
        aria-label={`Customer details for ${customer.name}`}
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="eligible-drawer__header">
          <div>
            <span>Sample customer</span>
            <h3>{customer.name}</h3>
            <small>{customer.id}</small>
          </div>
          <button type="button" aria-label="Close customer details" onClick={onClose}><X size={18} /></button>
        </div>

        <div className="eligible-drawer__profile">
          <div className="eligible-drawer__avatar"><UserRound size={23} /></div>
          <div>
            <strong>{customer.plugin}</strong>
            <span>{customer.platform}</span>
          </div>
        </div>

        <section className="eligible-drawer__section">
          <h4>Eligibility reason</h4>
          {customer.matches.length ? (
            <>
              <div className="eligible-drawer__callout">
                <span>Primary match</span>
                <strong>{primaryMatch.category}</strong>
                <p>{primaryMatch.trigger}</p>
              </div>
              <div className="eligible-drawer__matches">
                <span>All matched criteria</span>
                {customer.matches.map((match) => (
                  <div key={`${match.category}-${match.trigger}`}>
                    <strong>{match.category}</strong>
                    <p>{match.trigger}</p>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <p className="eligible-drawer__muted">No approved trigger matched.</p>
          )}
        </section>

        <section className="eligible-drawer__section eligible-drawer__details">
          <h4>Customer and request details</h4>
          <dl>
            <div><dt>Eligibility evaluation date</dt><dd>{customer.evaluationDate}</dd></div>
            <div><dt>Eligibility status</dt><dd>{customer.eligibilityStatus}</dd></div>
            <div><dt>Review-request status</dt><dd>{customer.requestStatus}</dd></div>
          </dl>
        </section>

        <section className="eligible-drawer__section">
          <h4>Fictional customer context</h4>
          <p>{customer.context}</p>
        </section>

        <div className="eligible-drawer__draft">
          <strong>Review-request draft</strong>
          <span>{customer.requestStatus === 'Not started' ? 'No draft in this sample status.' : `Draft state: ${customer.requestStatus}.`}</span>
        </div>
      </aside>
    </div>
  )
}

export default EligibleCustomersPage
