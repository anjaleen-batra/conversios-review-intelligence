export const overviewMetrics = {
  eligibleCustomers: 48,
  requestsDrafted: 36,
  requestsSent: 28,
  followUpsPending: 8,
  incomingReviews: 24,
  repliesAwaitingApproval: 5,
}

export const sentimentSummary = [
  { label: 'Positive', count: 14, tone: 'positive' },
  { label: 'Neutral', count: 6, tone: 'neutral' },
  { label: 'Negative', count: 4, tone: 'negative' },
]

export const requestSummary = [
  { label: 'Drafted', count: 36, tone: 'drafted' },
  { label: 'Sent', count: 28, tone: 'sent' },
  { label: 'Pending', count: 8, tone: 'pending' },
]

export const recentActivity = [
  {
    id: 'activity-1',
    text: 'Mira Patel became eligible.',
    detail: 'Milestone Achievers · 100 tracked conversions',
    time: '18 min ago',
  },
  {
    id: 'activity-2',
    text: 'Review-request email drafted.',
    detail: 'For Jordan Lee · WooCommerce',
    time: '46 min ago',
  },
  {
    id: 'activity-3',
    text: 'Incoming review received.',
    detail: 'Conversios GA4 · Shopify',
    time: '1 hr ago',
  },
  {
    id: 'activity-4',
    text: 'Reply draft awaiting human approval.',
    detail: 'Sample review RV-1024',
    time: '2 hrs ago',
  },
]

export const repliesAwaitingApproval = [
  {
    id: 'reply-1',
    reviewer: 'Jordan Lee',
    plugin: 'Conversios Pixel · Shopify',
    preview: 'Thank you for sharing your experience...',
    date: 'Dec 21',
  },
  {
    id: 'reply-2',
    reviewer: 'Mira Patel',
    plugin: 'Conversios GA4 · WooCommerce',
    preview: 'We appreciate the detailed feedback...',
    date: 'Dec 21',
  },
  {
    id: 'reply-3',
    reviewer: 'Alex Morgan',
    plugin: 'Conversios CAPI · Shopify',
    preview: 'Thank you for helping us identify...',
    date: 'Dec 20',
  },
]

export const recentReviews = [
  {
    id: 'review-1',
    reviewer: 'Jordan Lee',
    plugin: 'Conversios Pixel',
    platform: 'Shopify',
    rating: 5,
    sentiment: 'Positive',
    date: 'Dec 21, 2026',
  },
  {
    id: 'review-2',
    reviewer: 'Mira Patel',
    plugin: 'Conversios GA4',
    platform: 'WooCommerce',
    rating: 4,
    sentiment: 'Positive',
    date: 'Dec 20, 2026',
  },
  {
    id: 'review-3',
    reviewer: 'Alex Morgan',
    plugin: 'Conversios CAPI',
    platform: 'Shopify',
    rating: 3,
    sentiment: 'Neutral',
    date: 'Dec 19, 2026',
  },
  {
    id: 'review-4',
    reviewer: 'Taylor Kim',
    plugin: 'Conversios Enhanced Conversions',
    platform: 'WooCommerce',
    rating: 2,
    sentiment: 'Negative',
    date: 'Dec 18, 2026',
  },
]
