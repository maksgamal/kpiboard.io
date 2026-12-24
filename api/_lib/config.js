// Identifiers for the ClickUp client portal.
//
// These are space-level field ids, so every client folder shares them. That is
// deliberate: fields created on a list or folder are copied with new ids when
// the folder is duplicated, which would leave the webhooks guessing which id
// belongs to which client.

const WORKSPACE_ID = '1500550000015641';

const SPACE = {
  portal: '1500550000090435',   // KPI BOARD - Client Portal
  pipeline: '1500550000090517', // KPI BOARD - Pipeline (private)
};

const LIST = {
  leads: '1500550000117106',    // Pipeline > Inbound > Leads
};

// The template folder is cloned per paying client. Save
// "[Template] Client" as a folder template in the ClickUp UI once, then put
// its id in this env var - the API cannot create the template for us.
const CLIENT_FOLDER_TEMPLATE_ID = process.env.CLICKUP_CLIENT_FOLDER_TEMPLATE_ID || '';

// Space-level custom fields on the portal.
const FIELD = {
  stripeCustomerId: '3e954d6a-95d1-4ea6-a94e-cb34f58cc69e', // short_text, hidden from guests
  plan: '3da6f2b2-dfba-4029-bfa1-76644d321744',             // drop_down
  billingEmail: 'eec0e0c2-7067-4351-b760-547ec9fae7ff',     // email, hidden from guests
  portalContact: '7a4093d7-e2fd-4967-8f40-70725cbb7b7c',    // email
  accessStatus: '6af32435-106f-43a5-8a9a-62e78bfa9d2a',     // drop_down
  tenantDomain: '6a6d5437-219f-4616-905c-021abc700cd1',     // short_text
  blockedOn: '024a5760-310e-457f-8c61-39ea541852e3',        // drop_down
  effort: '4334223a-f98d-4377-9214-ca6dfb5cf5cc',           // drop_down, hidden from guests
  refreshSchedule: 'e20b40ad-2893-41b5-a6d7-15e54b5bd949',  // drop_down
  requestType: '116e4b7a-82ff-4aad-a50f-a11d62cae7cd',      // drop_down
  dataSource: 'c09b1647-41c5-4df3-8b00-6c6831b05694',       // labels
  targetDate: 'e3b12e99-99eb-4712-b7fc-c12cd3d49175',       // date
  powerBiWorkspace: 'cbe320f9-269d-4196-a81f-b583c6a573f9', // short_text
  needsClientInput: '839a1735-0bbb-4a82-a8b1-ca298704c0c9', // checkbox
};

// Dropdown values are set by option id, never by label: renaming an option in
// the UI would silently break a label-based write.
const PLAN = {
  trial: 'adce1d1a-f485-49a1-9907-a80372715f7f',
  subscription: 'e772ceec-e177-4dff-991e-f3ebe43ab181',
  oneOff: '6c96e448-b89b-4598-9d6b-0ba6a050bafb',
  pastDue: 'f0d9f2f6-dd97-4e06-b407-5e939416bdc8',
  cancelled: 'bc649600-b4a4-4382-a8bf-4cad1fd22cc0',
};

const ACCESS = {
  notStarted: 'ea216d59-6826-4551-9226-78b45b2e61e6',
  inviteSent: '60c88bb5-77f1-4b5b-ae8f-285934f6f382',
  portalActive: '79818e12-b92e-4825-9d3f-ddd7c218cd4c',
  powerBiGranted: '181a700d-7f27-4641-b62c-017302acba84',
  revoked: '165b5725-fd39-44e8-8fff-4569776c88f2',
};

// Leads list (Pipeline space) - a different field set from the portal.
const LEAD_FIELD = {
  source: 'b03c6324-0bf8-4bc0-8e9c-f3b6b62c9f9a',
  fit: 'ea2b7c78-e7d6-40de-9d0d-93a450e0d1ce',
  email: '6132f384-484b-443f-b16c-cbe87bea154b',
  phone: '2460d709-f019-4c7e-8627-aee7d405a44c',
  stack: 'e99761ff-2de0-4f2b-b30c-04d3543a8d86',
  campaign: '452396af-e63b-462e-8696-39187d8f377a',
};

// Option ids on the Leads list's dropdowns.
const LEAD_SOURCE = {
  metaLeadForm: '45dec9e3-b5a2-4ab4-a209-902414e080a3',
  siteBookCall: '53137f27-04f9-4ec7-bea0-9f36b47bec69',
  siteContactForm: '8e6117e0-8369-430e-afc3-029dcf483bc4',
  referral: '422d89cc-df9b-49bc-a0b1-db39cfa73897',
  outbound: '4948bfb1-a9fd-4c17-ab42-421d98272fde',
  other: '947b29e4-b90c-41e2-8b95-ac79b8c7d367',
};

const LEAD_FIT = {
  qualified: 'a05bcee1-50ce-4528-a413-1f7738a68627',
  unknown: '386b5627-1891-448d-bfa1-fcec15131144',
  junk: 'ab9d3a6c-c913-43cd-9de3-13c030a6f60c',
};

module.exports = {
  WORKSPACE_ID,
  SPACE,
  LIST,
  CLIENT_FOLDER_TEMPLATE_ID,
  FIELD,
  PLAN,
  ACCESS,
  LEAD_FIELD,
  LEAD_SOURCE,
  LEAD_FIT,
};
