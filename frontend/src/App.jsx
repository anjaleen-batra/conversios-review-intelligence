import { useCallback, useMemo, useState } from 'react'
import {
  Controls,
  Handle,
  MarkerType,
  MiniMap,
  Position,
  ReactFlow,
} from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import {
  CheckCircle2,
  ClipboardCheck,
  Mail,
  RefreshCw,
  SearchCheck,
  Send,
  ShieldCheck,
  UserRoundCheck,
  UsersRound,
  X,
} from 'lucide-react'
import './App.css'

const iconMap = {
  ShieldCheck,
  Mail,
  RefreshCw,
  SearchCheck,
  Send,
}

const agents = [
  {
    id: 'eligibility',
    name: 'Eligibility Agent',
    shortDescription: 'Identifies customers who qualify for review requests.',
    status: 'Prototype',
    statusTone: 'prototype',
    icon: 'ShieldCheck',
    description:
      'A proposed logical agent that evaluates approved eligibility information before a customer enters the review-request workflow.',
    responsibilities: [
      'Checks customer information.',
      'Evaluates the approved eligibility categories and triggers.',
      'Determines whether a customer qualifies for a review request.',
      'Prevents ineligible customers from entering the workflow.',
    ],
    inputs: ['Customer and plugin information', 'Eligibility evaluation date'],
    outputs: ['Eligibility result', 'Matched categories and triggers'],
    approvedEligibilityCategories: [
      {
        category: 'Product Usage and Activity',
        triggers: [
          'Successfully installed the plugin.',
          'Used the plugin for at least one month.',
        ],
      },
      {
        category: 'Milestone Achievers',
        triggers: [
          'Achieved milestones such as 100 tracked conversions.',
        ],
      },
      {
        category: 'Subscription Lifecycle',
        triggers: [
          'Renewed or upgraded their subscription.',
        ],
      },
      {
        category: 'Positive Customer Support Experience',
        triggers: [
          'Support ticket successfully resolved.',
          'Requested feature subsequently developed and released.',
          'Reported plugin conflict or glitch successfully resolved by the team.',
        ],
      },
    ],
    tools: ['Deterministic eligibility logic', 'Customer data source', 'Rules/configuration'],
    statusDetail:
      'The existing Python prototype implements related eligibility checking, but this architecture is a proposed frontend representation rather than five deployed autonomous agents.',
  },
  {
    id: 'review-request',
    name: 'Review Request Agent',
    shortDescription: 'Creates personalized review-request emails for eligible customers.',
    status: 'Frontend demo',
    statusTone: 'demo',
    icon: 'Mail',
    description:
      'A proposed logical agent for preparing personalized review requests and choosing an appropriate review platform.',
    responsibilities: [
      'Receives eligible customer information.',
      'Generates personalized email subject lines and content.',
      'Uses customer and plugin information for personalization.',
      'Selects the appropriate review platform.',
      'Uses email sending only when an integration is available.',
      'For Shopify customers, review requests must be email-only. Do not use pop-ups or in-app review-request prompts.',
      'Email content should follow a personalized email story rather than a generic review-request message.',
    ],
    inputs: ['Eligible customer', 'Plugin information', 'Review platform'],
    outputs: ['Personalized review-request draft', 'Request status'],
    tools: ['Email drafting templates', 'Email-sending integration (planned)', 'Platform configuration'],
    statusDetail:
      'Email drafting exists in the Python prototype. This Agent Architecture view is a frontend demonstration; no email is sent.',
  },
  {
    id: 'follow-up',
    name: 'Follow-up Agent',
    shortDescription: 'Manages configurable reminders for unanswered requests.',
    status: 'Planned',
    statusTone: 'planned',
    icon: 'RefreshCw',
    description:
      'A proposed logical agent that manages reminders for unanswered review requests.',
    responsibilities: [
      'Tracks whether a customer has responded.',
      'Determines whether a follow-up reminder is appropriate.',
      'Manages reminder timing and frequency.',
      'Stops follow-ups when a review is received or the campaign ends.',
      'Maintains follow-up history.',
    ],
    inputs: ['Review-request status', 'Response state', 'Configurable reminder policy'],
    outputs: ['Follow-up decision', 'Reminder schedule/history'],
    tools: ['Campaign tracking', 'Reminder configuration', 'Email integration (planned)'],
    statusDetail:
      'This capability is part of the proposed architecture and is not represented as an implemented autonomous agent.',
  },
  {
    id: 'review-intelligence',
    name: 'Review Analysis Agent',
    shortDescription: 'Monitors and analyses incoming public customer reviews.',
    status: 'Prototype',
    statusTone: 'prototype',
    icon: 'SearchCheck',
    description:
      'A proposed logical agent that independently monitors incoming public reviews and prepares review information for the Reply Agent.',
    responsibilities: [
      'Detects incoming reviews when a platform integration is available.',
      'Identifies the relevant plugin and review platform.',
      'Analyses review sentiment and content.',
      'Organizes reviews for the Conversios team.',
      'Passes review information to Reply Agent.',
      'Monitors incoming public reviews independently of the review-request and follow-up workflow.',
    ],
    inputs: ['Incoming public review', 'Plugin/platform information'],
    outputs: ['Analyzed review', 'Organized review record'],
    tools: ['Review platform integration (planned)', 'Sentiment/content analysis', 'Review classification'],
    statusDetail:
      'Related review validation and classification exist in the Python prototype. No review platform integration or autonomous agent runtime is implemented.',
  },
  {
    id: 'reply-management',
    name: 'Reply Agent',
    shortDescription: 'Creates reply drafts for human approval and publishing.',
    status: 'Prototype',
    statusTone: 'prototype',
    icon: 'Send',
    description:
      'A proposed logical agent for understanding incoming reviews and managing approved reply drafts.',
    responsibilities: [
      'Understand the incoming review.',
      'Generate a personalized reply draft.',
      'Maintain reply status.',
      'Send drafts for human approval.',
      'Support publishing only after approval and integration availability.',
      'Never publishes a public reply without explicit human approval.',
    ],
    inputs: ['Analyzed incoming review', 'Plugin/customer context'],
    outputs: ['Reply draft', 'Approval status'],
    tools: ['Reply drafting', 'Human approval workflow', 'Publishing integration (planned)'],
    statusDetail:
      'The Python prototype includes deterministic suggested-reply and local approval/rejection logic. No public replies are published.',
  },
]

const agentsById = Object.fromEntries(agents.map((agent) => [agent.id, agent]))

function AgentNode({ id, data, selected }) {
  const agent = agentsById[id]
  const Icon = iconMap[agent.icon]

  return (
    <button
      type="button"
      className={`agent-card ${selected ? 'selected' : ''}`}
      onClick={() => data.onSelect(id)}
      aria-label={`View details for ${agent.name}`}
    >
      <Handle type="target" position={Position.Top} className="agent-card__handle" />
      <div className="agent-card__top">
        <span className="agent-card__icon"><Icon size={19} strokeWidth={1.8} /></span>
        <span className={`status status--${agent.statusTone}`}>{agent.status}</span>
      </div>
      <h3>{agent.name}</h3>
      <p>{agent.shortDescription}</p>
      <Handle type="source" position={Position.Bottom} className="agent-card__handle" />
    </button>
  )
}

function StageNode({ data }) {
  const Icon = data.icon === 'approval' ? ClipboardCheck : data.icon === 'incoming' ? UsersRound : CheckCircle2
  return (
    <div className={`stage-callout ${data.kind}`}>
      <Handle type="target" position={Position.Top} className="stage-callout__handle" />
      <Icon size={16} />
      <span>{data.label}</span>
      {data.source && <Handle type="source" position={Position.Bottom} className="stage-callout__handle" />}
    </div>
  )
}

function AgentDetails({ agent, onClose }) {
  if (!agent) {
    return (
      <aside className="details-panel details-panel--empty">
        <div className="details-panel__empty-icon"><UserRoundCheck size={22} /></div>
        <h2>Agent details</h2>
        <p>Select an agent card to inspect its proposed responsibilities and implementation status.</p>
      </aside>
    )
  }

  return (
    <aside className="details-panel">
      <button className="details-panel__close" type="button" onClick={onClose} aria-label="Close details">
        <X size={18} />
      </button>
      <span className={`status status--${agent.statusTone}`}>{agent.status}</span>
      <h2>{agent.name}</h2>
      <p className="details-panel__description">{agent.description}</p>

      <DetailSection title="Responsibilities">
        <ul>{agent.responsibilities.map((item) => <li key={item}>{item}</li>)}</ul>
      </DetailSection>
      <DetailSection title="Inputs">
        <LineItems items={agent.inputs} />
      </DetailSection>
      <DetailSection title="Outputs">
        <LineItems items={agent.outputs} />
      </DetailSection>
      {agent.approvedEligibilityCategories && (
        <DetailSection title="Approved Eligibility Categories">
          <div className="eligibility-categories">
            {agent.approvedEligibilityCategories.map((group) => (
              <section className="eligibility-category" key={group.category}>
                <h4>{group.category}</h4>
                <ul>
                  {group.triggers.map((trigger) => <li key={trigger}>{trigger}</li>)}
                </ul>
              </section>
            ))}
          </div>
        </DetailSection>
      )}
      <DetailSection title="Tools / integrations">
        {agent.approvedEligibilityCategories || ['review-request', 'follow-up', 'review-intelligence', 'reply-management'].includes(agent.id) ? (
          <LineItems items={agent.tools} />
        ) : (
          <Tags items={agent.tools} />
        )}
      </DetailSection>
      <DetailSection title="Implementation status">
        <p>{agent.statusDetail}</p>
      </DetailSection>
    </aside>
  )
}

function DetailSection({ title, children }) {
  return (
    <section className="detail-section">
      <h3>{title}</h3>
      {children}
    </section>
  )
}

function Tags({ items }) {
  return <div className="tag-list">{items.map((item) => <span key={item}>{item}</span>)}</div>
}

function LineItems({ items }) {
  return (
    <div className="line-items">
      {items.map((item) => <div key={item}>{item}</div>)}
    </div>
  )
}

function App() {
  const [selectedAgentId, setSelectedAgentId] = useState(null)

  const selectAgent = useCallback((id) => setSelectedAgentId(id), [])

  const nodeTypes = useMemo(() => ({ agent: AgentNode, stage: StageNode }), [])

  const nodes = useMemo(() => [
    { id: 'eligibility', type: 'agent', position: { x: 30, y: 170 }, data: { onSelect: selectAgent } },
    { id: 'review-request', type: 'agent', position: { x: 300, y: 170 }, data: { onSelect: selectAgent } },
    { id: 'follow-up', type: 'agent', position: { x: 570, y: 170 }, data: { onSelect: selectAgent } },
    { id: 'incoming', type: 'stage', position: { x: 875, y: 90 }, data: { label: 'Incoming public reviews', icon: 'incoming', kind: 'incoming', source: true } },
    { id: 'review-intelligence', type: 'agent', position: { x: 875, y: 220 }, data: { onSelect: selectAgent } },
    { id: 'reply-management', type: 'agent', position: { x: 875, y: 390 }, data: { onSelect: selectAgent } },
    { id: 'human-approval', type: 'stage', position: { x: 875, y: 560 }, data: { label: 'Human Approval', icon: 'approval', kind: 'approval', source: true } },
    { id: 'reply-publishing', type: 'stage', position: { x: 875, y: 660 }, data: { label: 'Reply Publishing', icon: 'publishing', kind: 'publishing', source: false } },
  ], [selectAgent])

  const edges = useMemo(() => [
    { id: 'eligibility-request', source: 'eligibility', target: 'review-request', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'request-follow-up', source: 'review-request', target: 'follow-up', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'incoming-intelligence', source: 'incoming', target: 'review-intelligence', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'intelligence-reply', source: 'review-intelligence', target: 'reply-management', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'reply-approval', source: 'reply-management', target: 'human-approval', markerEnd: { type: MarkerType.ArrowClosed } },
    { id: 'approval-publishing', source: 'human-approval', target: 'reply-publishing', markerEnd: { type: MarkerType.ArrowClosed } },
  ], [])

  const selectedAgent = selectedAgentId ? agentsById[selectedAgentId] : null

  return (
    <main className="studio">
      <header className="studio-header">
        <div>
          <span className="studio-header__eyebrow">Conversios</span>
          <h1>Agent Architecture</h1>
        </div>
      </header>

      <section className="studio-workspace">
        <div className="workflow-column">
          <div className="flow-container">
            <ReactFlow
              nodes={nodes}
              edges={edges}
              nodeTypes={nodeTypes}
              fitView
              fitViewOptions={{ padding: 0.18 }}
              minZoom={0.35}
              maxZoom={1.8}
              nodesDraggable
              nodesConnectable={false}
              elementsSelectable
              defaultEdgeOptions={{ type: 'smoothstep', style: { stroke: '#8d949e', strokeWidth: 1.5 } }}
              onNodeClick={(_, node) => node.type === 'agent' && setSelectedAgentId(node.id)}
            >
              <Controls showInteractive={false} />
              <MiniMap pannable zoomable />
            </ReactFlow>
            <div className="workflow-label workflow-label--request">
              <span>Review-request workflow</span>
            </div>
            <div className="workflow-label workflow-label--review">
              <span>Incoming-review workflow</span>
            </div>
          </div>
        </div>
        <AgentDetails agent={selectedAgent} onClose={() => setSelectedAgentId(null)} />
      </section>
    </main>
  )
}

export default App
