import http from 'k6/http';
import { check, sleep } from 'k6';

// Spike test: a small steady load, a sudden jump to many users, then back down.
//
// Environment variables:
//   BASE_URL     base URL of the running app
//   LOW_VUS      steady load before and after the spike (default 5)
//   SPIKE_VUS    users during the spike (default 60)

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const LOW_VUS = Number(__ENV.LOW_VUS || 5);
const SPIKE_VUS = Number(__ENV.SPIKE_VUS || 60);

export const options = {
  scenarios: {
    spike: {
      executor: 'ramping-vus',
      startVUs: LOW_VUS,
      stages: [
        { duration: '10s', target: LOW_VUS }, // steady baseline
        { duration: '5s', target: SPIKE_VUS }, // sudden jump
        { duration: '15s', target: SPIKE_VUS }, // hold the spike
        { duration: '5s', target: LOW_VUS }, // drop back down
        { duration: '10s', target: LOW_VUS }, // recovery
      ],
    },
  },
  thresholds: {},
};

export default function () {
  const health = http.get(`${BASE_URL}/health`);
  check(health, { 'GET /health returns 200': (r) => r.status === 200 });

  const tasks = http.get(`${BASE_URL}/tasks`);
  check(tasks, { 'GET /tasks returns 200': (r) => r.status === 200 });

  const stats = http.get(`${BASE_URL}/tasks/stats`);
  check(stats, { 'GET /tasks/stats returns 200': (r) => r.status === 200 });

  sleep(0.2);
}
