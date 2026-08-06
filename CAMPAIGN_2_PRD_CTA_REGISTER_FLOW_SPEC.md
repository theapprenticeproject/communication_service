# 🚀 Implementation Specification: Campaign 2 (PRD_CTA_Register_Flow)

### 1. Flow ID
`40762` (or the actual Flow ID assigned when created in Glific)

### 2. Campaign Name
`Campaign 2` (Must exactly match the Campaign Name in Frappe for metadata lookup).

### 3. Overall Objective
To prompt the teacher (or group) to forward the student registration link and explainer video to their students. This bridges the Stage 6 to 7 gap (Student Registration Handoff) by providing a ready-to-forward message that removes the need for the teacher to explain the program themselves.

### 4. Flow Requirements
- **Webhook Requirement**: Yes (to fetch the dynamic registration link and deadline).
- **Send Message nodes**: 2 (First message is the instruction for the teacher, second is the forwardable student template).
- **Wait for Response**: No.
- **Router**: No.
- **Media**: Yes (1-minute explainer video).
- **HSM Templates**: No (Standard messages are allowed for WhatsApp Group flows).

### 5. Exact Execution Order
1. **Call Webhook Node**: Calls Frappe backend to fetch Dynamic Context (registration links, dates).
2. **Send Message Node 1**: Sends the instruction message to the teacher/group.
3. **Send Message Node 2**: Sends the actual student-facing template with the explainer video attached.

### 6. Node Configuration Details

#### Node 1: Call Webhook
- **Method**: POST
- **URL**: `http://35.223.204.121:8000/api/method/tap_buddy.dynamic_context.api.handle`
- **Result Name**: `call_webhook`
- **Headers**:
  - `Accept`: `application/json`
  - `Content-Type`: `application/json`
- **Exact POST Body**:
```json
{
  "flow_id": "builtin_onboarding",
  "phone": "@contact.phone",
  "campaign": "Campaign 2",
  "secret": "1234567890asdfgh"
}
```

#### Node 2: Send Message (Instruction to Teacher)
- **Media**: None
- **Exact Hindi Text**:
*Teachers*, कृपया इसे आज ही अपनी कक्षा के व्हाट्सऐप समूह में साझा करें। 🙌

*(Note: Addressed to "Teachers" as per the Message Creation Guidelines for Broadcasts, since `@contact.name` does not resolve in group flows).*

#### Node 3: Send Message (Student Forward Template)
- **Media**: The explainer video (hosted via jsDelivr, see section 10).
- **Exact Hindi Text**:
🎉 TAP में आपका स्वागत है!

TAP के बारे में जानने के लिए यह 1 मिनट का वीडियो देखें 👆

⏱️ इसके बाद यहाँ *रजिस्टर* करें — इसमें सिर्फ़ *2 मिनट* लगेंगे: @results.call_webhook.context.registration_portal_link

✅ अपनी पहली गतिविधि मिस न हो, इसके लिए *@results.call_webhook.context.registration_deadline तक रजिस्टर* ज़रूर करें।

### 7. Variables Used
- `@results.call_webhook.context.registration_portal_link`: The URL where students will register.
- `@results.call_webhook.context.registration_deadline`: The final date for registration.

### 8. Campaign Metadata Fields Required (in Frappe)
When creating the `TAP Campaign` in Frappe, you must supply these variables in the **Flow Custom Parameters (JSON)** field so the webhook can retrieve them:

```json
{
  "registration_portal_link": "https://tap.example.com/register",
  "registration_deadline": "31 August"
}
```
- **Targeting Type**: WhatsApp Group (or WhatsApp Group Collection)
- **Glific Flow**: `40762`

### 9. Media Assets
- **Asset**: Student Registration Video
- **Original Source**: [Google Drive Link](https://drive.google.com/file/d/1j3oltL2mZ8cwIEA0CTiwWJlfHldmNnSs/view?usp=drive_link)
- **Hosting Instruction**: 
  1. Download the `.mp4` video from the Google Drive link.
  2. Upload it to the `tap-buddy-assets` GitHub repository under a folder like `campaigns/campaign2/`.
  3. Generate the jsDelivr CDN URL (e.g., `https://cdn.jsdelivr.net/gh/<github-user>/tap-buddy-assets@main/campaigns/campaign2/student_video.mp4`).
  4. Paste this CDN URL into the Glific media attachment field for Node 3.

### 10. Step-by-Step Glific Implementation Instructions
1. **Create the Flow**: In Glific, create a new flow named `PRD_CTA_Register_Flow` (Flow ID: 40762).
2. **Add Webhook**: Create the "Call Webhook" node as configured above. Ensure the result name is exactly `call_webhook`.
3. **Add First Message**: Drag a "Send Message" node, connect it to the webhook's `Success (200)` output, and paste the Node 2 text.
4. **Add Second Message**: Drag another "Send Message" node, connect it to the previous message. Paste the jsDelivr video URL in the media field, and the Node 3 text in the body.
5. **Publish**: Save and Publish the flow.
6. **Frappe Sync**: Ensure Frappe has a campaign named exactly `Campaign 2` with the required custom parameters.

### 11. Backend Consistency Verification
- **Registry Check**: `builtin_onboarding` expects fields `registration_portal_link` and `registration_deadline` (verified in `flow_registry.json`).
- **Dynamic Context**: The `api.py` and `campaign_context_builder.py` merge Frappe JSON params with the default schema perfectly, making `@results.call_webhook.context.X` variables safely accessible in Glific.
- **Media**: Glific's requirement for direct public URLs is satisfied via the jsDelivr GitHub architecture.

### Final Node Sequence Diagram
`Call Webhook (Fetch links/dates)` ➡️ `Send Message (Teacher Intro)` ➡️ `Send Message (Student Video + Registration Link)`
