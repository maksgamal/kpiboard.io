// A thin ClickUp REST v2 client for the webhooks.
//
// This talks to api.clickup.com directly, so it is not limited to the handful
// of operations the ClickUp MCP connector exposes - folder-from-template and
// guest invites are reachable here and are not there.

const { WORKSPACE_ID } = require('./config');

const BASE = 'https://api.clickup.com/api/v2';

class ClickUpError extends Error {
  constructor(status, body, path) {
    super(`ClickUp ${status} on ${path}: ${typeof body === 'string' ? body : JSON.stringify(body)}`);
    this.name = 'ClickUpError';
    this.status = status;
    this.body = body;
    this.path = path;
  }
}

async function call(method, path, body) {
  const token = process.env.CLICKUP_API_TOKEN;
  if (!token) throw new Error('CLICKUP_API_TOKEN is not set');

  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: {
      Authorization: token,
      'Content-Type': 'application/json',
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  const text = await res.text();
  let parsed = text;
  try { parsed = text ? JSON.parse(text) : null; } catch (_) { /* keep the raw text */ }

  if (!res.ok) throw new ClickUpError(res.status, parsed, path);
  return parsed;
}

const get = (path) => call('GET', path);
const post = (path, body) => call('POST', path, body);
const put = (path, body) => call('PUT', path, body);

/**
 * Find a task anywhere in a space by the value of a custom field.
 * Used for idempotency: a Stripe event may arrive more than once, and the
 * second delivery must find the client it created the first time.
 */
async function findTaskByField(spaceId, fieldId, value) {
  const filter = encodeURIComponent(JSON.stringify([
    { field_id: fieldId, operator: '=', value },
  ]));
  const data = await get(
    `/team/${WORKSPACE_ID}/task?space_ids[]=${spaceId}` +
    `&custom_fields=${filter}&include_closed=true&subtasks=true`
  );
  return (data && data.tasks && data.tasks[0]) || null;
}

async function createFolderFromTemplate(spaceId, templateId, name) {
  return post(`/space/${spaceId}/folder_template/${templateId}`, { name });
}

async function listsInFolder(folderId) {
  const data = await get(`/folder/${folderId}/list`);
  return (data && data.lists) || [];
}

async function createTask(listId, task) {
  return post(`/list/${listId}/task`, task);
}

async function setField(taskId, fieldId, value) {
  return post(`/task/${taskId}/field/${fieldId}`, { value });
}

async function comment(taskId, text, notifyAll = false) {
  return post(`/task/${taskId}/comment`, { comment_text: text, notify_all: notifyAll });
}

/**
 * Invite a guest and give them one folder.
 *
 * ClickUp documents both guest endpoints as Enterprise-plan only, so on a
 * lower plan this throws and the caller is expected to fall back to a task
 * asking a human to invite from the UI. Never let it fail the whole webhook:
 * the payment has already gone through by then.
 */
async function inviteGuestToFolder(email, folderId, permission = 'read') {
  const invited = await post(`/team/${WORKSPACE_ID}/guest`, {
    email,
    can_edit_tags: false,
    can_see_time_spent: false,
    can_see_time_estimated: false,
    can_create_views: false,
  });

  const guestId =
    (invited && invited.team && invited.team.guests || [])
      .map((g) => g.user && g.user.id)
      .filter(Boolean)
      .pop();

  if (!guestId) throw new Error(`ClickUp returned no guest id for ${email}`);

  await post(`/folder/${folderId}/guest/${guestId}`, { permission_level: permission });
  return guestId;
}

module.exports = {
  ClickUpError,
  call,
  get,
  post,
  put,
  findTaskByField,
  createFolderFromTemplate,
  listsInFolder,
  createTask,
  setField,
  comment,
  inviteGuestToFolder,
};
