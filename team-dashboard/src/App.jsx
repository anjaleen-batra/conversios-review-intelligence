import { useState } from 'react'
import {
  BarChart3,
  Bell,
  ChevronDown,
  CircleUserRound,
  Inbox,
  Mail,
  Menu,
  MessageSquareReply,
  PanelLeftClose,
  UsersRound,
  X,
} from 'lucide-react'
import OverviewPage from './components/OverviewPage'
import EligibleCustomersPage from './components/EligibleCustomersPage'
import EmailManagementPage from './components/EmailManagementPage'
import IncomingReviewsPage from './components/IncomingReviewsPage'
import ReplyManagementPage from './components/ReplyManagementPage'
import './App.css'

const navigation = [
  { id: 'overview', label: 'Overview', icon: BarChart3 },
  { id: 'eligible-customers', label: 'Eligible Customers', icon: UsersRound },
  { id: 'email-management', label: 'Email Management', icon: Mail },
  { id: 'incoming-reviews', label: 'Incoming Reviews', icon: Inbox },
  { id: 'reply-management', label: 'Reply Management', icon: MessageSquareReply },
]

function App() {
  const [activeSection, setActiveSection] = useState('overview')
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false)

  const activeLabel =
    navigation.find((item) => item.id === activeSection)?.label ?? 'Overview'

  const selectSection = (sectionId) => {
    setActiveSection(sectionId)
    setMobileSidebarOpen(false)
  }

  return (
    <div className="dashboard-app">
      {mobileSidebarOpen && (
        <button
          className="mobile-overlay"
          type="button"
          aria-label="Close navigation"
          onClick={() => setMobileSidebarOpen(false)}
        />
      )}

      <aside
        className={[
          'sidebar',
          sidebarOpen ? 'sidebar--open' : 'sidebar--collapsed',
          mobileSidebarOpen ? 'sidebar--mobile-open' : '',
        ].join(' ')}
      >
        <div className="sidebar__brand">
          <div className="sidebar__brand-mark">C</div>
          {sidebarOpen && (
            <div className="sidebar__brand-text">
              <strong>Conversios</strong>
              <span>Team Dashboard</span>
            </div>
          )}
          <button
            className="sidebar__mobile-close"
            type="button"
            aria-label="Close navigation"
            onClick={() => setMobileSidebarOpen(false)}
          >
            <X size={18} />
          </button>
        </div>

        <nav className="sidebar__nav" aria-label="Dashboard sections">
          <div className="sidebar__nav-label">{sidebarOpen ? 'Workspace' : ''}</div>
          {navigation.map((item) => {
            const Icon = item.icon
            const active = item.id === activeSection
            return (
              <button
                type="button"
                className={`sidebar__nav-item ${active ? 'active' : ''}`}
                onClick={() => selectSection(item.id)}
                title={!sidebarOpen ? item.label : undefined}
                key={item.id}
              >
                <Icon size={19} strokeWidth={1.8} />
                {sidebarOpen && <span>{item.label}</span>}
              </button>
            )
          })}
        </nav>

        <div className="sidebar__footer">
          <div className="sidebar__prototype">
            {sidebarOpen && (
              <>
                <strong>Prototype workspace</strong>
                <span>Sample data only</span>
              </>
            )}
          </div>
          <button
            className="sidebar__collapse"
            type="button"
            onClick={() => setSidebarOpen((open) => !open)}
            aria-label={sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
          >
            <PanelLeftClose
              size={18}
              className={sidebarOpen ? '' : 'sidebar__collapse-icon--flipped'}
            />
            {sidebarOpen && <span>{sidebarOpen ? 'Collapse' : 'Expand'}</span>}
          </button>
        </div>
      </aside>

      <div className={`dashboard-main ${sidebarOpen ? '' : 'dashboard-main--collapsed'}`}>
        <header className="topbar">
          <div className="topbar__left">
            <button
              className="topbar__menu"
              type="button"
              aria-label="Open navigation"
              onClick={() => setMobileSidebarOpen(true)}
            >
              <Menu size={20} />
            </button>
            <div>
              <h1>{activeLabel}</h1>
              <span>Conversios review operations</span>
            </div>
          </div>

          <div className="topbar__actions">
            <span className="demo-badge">Sample data</span>
            <button className="topbar__icon-button" type="button" aria-label="Notifications">
              <Bell size={19} />
              <span className="topbar__notification-dot" />
            </button>
            <button className="topbar__profile" type="button">
              <CircleUserRound size={21} />
              <span>
                <strong>Demo Team</strong>
                <small>Internal workspace</small>
              </span>
              <ChevronDown size={15} />
            </button>
          </div>
        </header>

        <main className="dashboard-content">
          {activeSection === 'overview' ? (
            <OverviewPage />
          ) : activeSection === 'eligible-customers' ? (
            <EligibleCustomersPage />
          ) : activeSection === 'email-management' ? (
            <EmailManagementPage />
          ) : activeSection === 'incoming-reviews' ? (
            <IncomingReviewsPage />
          ) : activeSection === 'reply-management' ? (
            <ReplyManagementPage />
          ) : (
            <section className="phase-placeholder">
              <span className="phase-placeholder__eyebrow">Team workspace</span>
              <h2>{activeLabel}</h2>
              <p>This operational page is not implemented in this phase.</p>
            </section>
          )}
        </main>
      </div>
    </div>
  )
}

export default App
