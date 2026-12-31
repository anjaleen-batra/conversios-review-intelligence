import { incomingReviews } from './incomingReviewsMockData.js'

export const replyStatuses = ['Pending approval', 'Approved', 'Rejected', 'Published (mock only)']
export const publishingStatuses = ['Not published', 'Published (mock only)']

const statusByReview = {
  'DEMO-REV-501': 'Pending approval',
  'DEMO-REV-502': 'Pending approval',
  'DEMO-REV-503': 'Pending approval',
  'DEMO-REV-504': 'Pending approval',
  'DEMO-REV-505': 'Approved',
  'DEMO-REV-506': 'Approved',
  'DEMO-REV-507': 'Approved',
  'DEMO-REV-508': 'Rejected',
  'DEMO-REV-509': 'Rejected',
  'DEMO-REV-510': 'Rejected',
  'DEMO-REV-511': 'Published (mock only)',
  'DEMO-REV-512': 'Published (mock only)',
  'DEMO-REV-513': 'Published (mock only)',
  'DEMO-REV-514': 'Published (mock only)',
}

const drafts = {
  'DEMO-REV-501': 'Hi Avery — thank you for highlighting the clarity of the GA4 setup guide and reporting view. We are glad the initial configuration has developed into a useful weekly reporting workflow for your WooCommerce team. We will also share your feedback with the documentation and reporting teams as they refine labels and setup examples.',
  'DEMO-REV-502': 'Hi Jordan — thank you for the practical feedback on Conversios Pixel. We are pleased the core Shopify setup and event tracking are working consistently, and we appreciate your request for more advanced custom-event examples. We have passed that documentation need to the product team.',
  'DEMO-REV-503': 'Hi Mira — thank you for explaining how standard CAPI use is working while advanced setup guidance remains unclear. We understand that better examples could reduce configuration time, especially for Shopify stores using custom events. We appreciate the balanced detail and will use it to improve guidance.',
  'DEMO-REV-504': 'Hi Taylor — thank you for reporting the differences between enhanced conversion values and WooCommerce order totals. We are sorry this creates uncertainty for campaign decisions and will treat the diagnostic gap you described as a priority. We appreciate the specific mention of interface reliability and reporting context.',
  'DEMO-REV-505': 'Hi Samira — thank you for noting that the GA4 reporting workflow is consistent and easy to find. We also appreciate the suggestion for more specific screen labels. We will share that documentation and usability feedback with the reporting team.',
  'DEMO-REV-506': 'Hi Alex — thank you for explaining the checkout compatibility problem and the extended effort needed to diagnose it. We are sorry the conflict required several rounds of messages and we appreciate the opportunity to improve both theme-update guidance and support handoffs.',
  'DEMO-REV-507': 'Hi Priya — thank you for recognizing the useful CAPI feature set while describing the gaps for less common hosting configurations. We understand that incomplete documentation can turn setup into trial and error, and we will pass these examples to the documentation team.',
  'DEMO-REV-508': 'Hi Noah — thank you for sharing that Conversios GA4 is dependable for daily reporting after onboarding and that support answered questions clearly. We are glad tracking now matches your Shopify orders consistently, and we appreciate the positive recognition.',
  'DEMO-REV-509': 'Hi Jamie — thank you for describing the limited testing detail in Conversios Pixel, particularly for stores with several plugins and custom checkout fields. We understand why clearer event-status information would make troubleshooting more confidence-inspiring and will use the feedback to improve diagnostics.',
  'DEMO-REV-510': 'Hi Morgan — we are sorry the duplicate CAPI server events and slow support resolution made troubleshooting difficult. Thank you for explaining that the source could not be separated between theme, app, and CAPI configuration. We will pass this account of the troubleshooting flow to the support and product teams.',
  'DEMO-REV-511': 'Hi Robin — thank you for explaining that Enhanced Conversions provides useful WooCommerce data once configured, while first-time setup guidance could be clearer. We are glad the feature set performs well and appreciate the constructive feedback on improving the initial configuration experience.',
  'DEMO-REV-512': 'Hi Dana — thank you for recognizing that the team resolved the tracking conflict and for noting that troubleshooting documentation remains uneven across theme combinations. We appreciate the balanced feedback and will use it to expand the documentation coverage for Shopify configurations.',
  'DEMO-REV-513': 'Hi Casey — we are sorry Conversios CAPI conflicted with another conversion plugin and left uncertain event data for several days. Thank you for identifying the unclear compatibility warning and plugin interaction as the main concern. We will share these details with the compatibility and diagnostics teams.',
  'DEMO-REV-514': 'Hi Riley — thank you for explaining that expected reporting controls are missing from your Enhanced Conversions experience even though they appear in documentation. We are sorry support confirmed a feature gap rather than a workflow issue and will share this mismatch for prioritization.',
}

const createdByReview = {
  'DEMO-REV-501': '2026-12-22', 'DEMO-REV-502': '2026-12-22',
  'DEMO-REV-503': '2026-12-22', 'DEMO-REV-504': '2026-12-22',
  'DEMO-REV-505': '2026-12-21', 'DEMO-REV-506': '2026-12-21',
  'DEMO-REV-507': '2026-12-21', 'DEMO-REV-508': '2026-12-20',
  'DEMO-REV-509': '2026-12-20', 'DEMO-REV-510': '2026-12-20',
  'DEMO-REV-511': '2026-12-19', 'DEMO-REV-512': '2026-12-19',
  'DEMO-REV-513': '2026-12-19', 'DEMO-REV-514': '2026-12-18',
}

const initialHistory = (review, status) => {
  const created = createdByReview[review.id]
  const history = [{ date: created, event: 'Fictional reply draft created', actor: 'Demo Reply Assistant' }]
  if (status === 'Pending approval') {
    history.push({ date: created, event: 'Fictional draft sent for human approval', actor: 'Demo Workflow' })
  }
  if (status === 'Approved') {
    history.push({ date: '2026-12-22', event: 'Fictional draft approved', actor: 'Demo Approver — Priya Shah' })
  }
  if (status === 'Rejected') {
    history.push({ date: '2026-12-22', event: 'Fictional draft rejected', actor: 'Demo Approver — Rahul Mehta' })
  }
  if (status === 'Published (mock only)') {
    history.push({ date: '2026-12-21', event: 'Fictional draft approved', actor: 'Demo Approver — Anika Rao' })
    history.push({ date: '2026-12-22', event: 'Fictional mock publishing completed', actor: 'Demo Publishing Stage' })
  }
  return history
}

export const replyRecords = incomingReviews.map((review, index) => {
  const status = statusByReview[review.id]
  const publishingStatus = status === 'Published (mock only)' ? 'Published (mock only)' : 'Not published'
  return {
    id: `DEMO-RPLY-${String(index + 501).padStart(3, '0')}`,
    reviewId: review.id,
    customerName: review.customerName,
    plugin: review.plugin,
    pluginPlatform: review.pluginPlatform,
    reviewDestination: review.reviewDestination,
    rating: review.rating,
    sentiment: review.sentiment,
    topics: [...review.topics],
    reviewTitle: review.title,
    reviewText: review.text,
    reviewDate: review.reviewDate,
    replyDraft: drafts[review.id],
    replyStatus: status,
    publishingStatus,
    createdDate: createdByReview[review.id],
    updatedDate: status === 'Published (mock only)' ? '2026-12-22' : status === 'Pending approval' ? createdByReview[review.id] : '2026-12-22',
    approver: status === 'Approved' ? 'Demo Approver — Priya Shah' : status === 'Published (mock only)' ? 'Demo Approver — Anika Rao' : null,
    rejectedBy: status === 'Rejected' ? 'Demo Approver — Rahul Mehta' : null,
    history: initialHistory(review, status),
  }
})
