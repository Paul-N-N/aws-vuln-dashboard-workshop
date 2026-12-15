// Demo page configuration — edit this if the API is redeployed.
// Default '/prod' = same-origin, proxied by nginx to API Gateway
// (the Docker/VPS deployment; see nginx.conf.template). This keeps the
// execute-api URL out of the public page entirely.
// For direct/localhost serving (e.g. python3 -m http.server), override
// per visit instead of editing this file:
//   http://localhost:8000/?api=https://<API_ID>.execute-api.<region>.amazonaws.com/prod
window.API_BASE_URL = '/prod';
