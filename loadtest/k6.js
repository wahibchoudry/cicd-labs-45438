import http from 'k6/http';
import { check, sleep } from 'k6';

// Mixed-workload load test for the Task API.
//
// Environment variables:
//   BASE_URL  base URL of the running app (default http://127.0.0.1:8000)
//   VUS       number of virtual users (default 10)
//   DURATION  test duration, e.g. 30s, 4m (default 30s)
//   GOALS     "1" (default) applies the performance goals as k6 thresholds,
//             "0" disables them for stress/spike/soak exploration.

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const VUS = Number(__ENV.VUS || 10);
const DURATION = __ENV.DURATION || '30s';
const USE_GOALS = (__ENV.GOALS || '1') !== '0';

export const options = {
  scenarios: {
    mixed_load: {
      executor: 'constant-vus',
      vus: VUS,
      duration: DURATION,
    },
  },
  thresholds: USE_GOALS
    ? {
        // Performance goals: p95 under 500 ms and error rate under 1%.
        http_req_duration: ['p(95)<500'],
        http_req_failed: ['rate<0.01'],
        checks: ['rate>0.99'],
      }
    : {},
};

export default function () {
  const health = http.get(`${BASE_URL}/health`);
  check(health, { 'GET /health returns 200': (r) => r.status === 200 });

  const tasks = http.get(`${BASE_URL}/tasks`);
  check(tasks, { 'GET /tasks returns 200': (r) => r.status === 200 });

  const search = http.get(`${BASE_URL}/tasks/search?q=task`);
  check(search, { 'GET /tasks/search returns 200': (r) => r.status === 200 });

  const stats = http.get(`${BASE_URL}/tasks/stats`);
  check(stats, { 'GET /tasks/stats returns 200': (r) => r.status === 200 });

  sleep(0.2);
}
