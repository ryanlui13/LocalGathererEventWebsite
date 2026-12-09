# Defensive Programming

## Rules

The event form enforces two rules:

- **ZIP code:** must contain exactly five digits. This is a format check for
  event locations. The browser pattern and JavaScript validator enforce it in
  `addEvents.html` and `inputValidation.js`
  

- **Capacity:** must be a whole number from 1 through 100,000. The form's number
  constraints and JavaScript validator enforce this in the same files.

The event handler displays the validation message and does not send the event
request if either rule fails; see [`app.js`](../frontend/js/app.js).

## Implementation

- **ZIP code:** enforces the length check via a regular expression and explicit comparison found in 
[`inputValidation.js` lines 3](../frontend/js/inputValidation.js#L3) and 
[`addEvents.html` lines 39](../frontend/addEvents.html#L39)
- **Capacity:** enforces the range and type check via explicit comparison and type coercion
[`inputValidation.js` line 8](../frontend/js/inputValidation.js#L8) and 
[`addEvents.html` line 43](../frontend/addEvents.html#L43)

## Tests and CI

[`inputValidation.test.js`](../frontend/test/inputValidation.test.js) covers valid
and invalid ZIP codes and capacities. The CI workflow at
[`ci.yml`](../.github/workflows/ci.yml) runs `npm test` for pushes and pull
requests, so these tests run in CI.

Zip code test:
- [`Accepted input` lines 9](../frontend/test/inputValidation.test.js#L9)
- [`Invalid input: non-integers present` lines 10](../frontend/test/inputValidation.test.js#L10)

Capacity test:
- [`Accepted input` lines 14](../frontend/test/inputValidation.test.js#L14)
- [`Invalid input: exceed maximum allowable capacity` lines 18](../frontend/test/inputValidation.test.js#L18)


[Passing CI URL](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/actions/runs/44850156761)

## Failure Handling

Event creation goes through the FastAPI gateway to the microservice. The gateway's
[`call_service` lines 29](../gateway/programPath.py#L29) gives each HTTP call a 5-second
timeout, attempts to reconnect at most three times with brief delay in between. 
If the call cannot reach the service, It returns HTTP 503 error and
[`check()` lines 62](../gateway/programPath.py#L62) propagates unsuccessful service responses to parent functions.

The event submit handler in [`app.js` lines 90](../frontend/js/app.js#L90) checks the response status and displays backend errors. It also catches network errors and shows a message, ex. [`app.js` lines 99](../frontend/js/app.js#L99), so the user gets feedback when something goes wrong.

## How to try it

Open the **Create an Event** page. Enter a ZIP code such as `12A45` or a
capacity such as `0` or `2.5`, then submit. The browser will reject the value
with a validation message, and the event request will not be sent.