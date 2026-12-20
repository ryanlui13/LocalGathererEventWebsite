# Team Project



**Group:** Group 2

**Members:** Elion Prelvukaj(prelvukajelion), ryan lui(ryanlui13), Mike Lin (mikelin001), YuHin Hau (YuHinHau), Ayden Rodriguez (Ayden-Rod)

## Product Vision

  **LocalGather** - A simple subscription platform for people who run small local events.

  **For** people who run small local events, like workshop hosts, class instructors, and neighborhood clubs,

  **who** find the big ticketing sites too complicated and too expensive for small gatherings, where their events get buried under large corporate ones,

  **LocalGather** is a simple subscription platform for creating event pages, tracking RSVPs, and handling ticket sales,

  **unlike** large ticketing platforms that take a cut of every ticket and focus on big events instead of local ones.

  **Our product** uses a low subscription price instead of per-ticket fees, and helps people find events happening near them.

## Prototype
Users interact with the provided input fields:
* Zip code: Simulates the users location to find an event location
* Start date: Earliest date to view events for
* End date: Latest date in their search window

Allowing users to view a catalog of localized and time relevant events.

## Running It

How a reader who has never seen this repo gets it running. Assume nothing.

## Docker

### Prerequisites

1. Install [Docker Desktop](https://www.docker.com/get-started/) 

(on Windows, it requires **WSL2** and **Virtual Machine Platform** enabled)

### Run the published image

0. If an image already exists:
```
docker pull mikelin001/se-project:1.0
```
1. Pull/Start the container:
```bash
docker run -d -p 8080:80 --name se-project mikelin001/se-project:1.0
```

Docker downloads the image from Docker Hub automatically if you don't have it.

2. Open http://localhost:8080 in your browser

3. To stop and remove the container:

```
docker stop se-project    #stops the container
docker rm se-project    #removes the container
docker rmi mikelin001/se-project:1.0 (Optional)   #removes the image
```

## Testing

```bash
npm run check #Runs linting, html, css, and javascript validation checks
npm test #Only runs javascript validation checks

```

## Architecture

See [docs/architecture.md](docs/architecture.md) and, for the microservice,
[docs/microservice.md](docs/microservice.md).

## Security and Privacy

See [docs/security-privacy.md](docs/security-privacy.md).

## Defensive Programming

See [docs/defensive-programming.md](docs/defensive-programming.md).

## Deployment

See [docs/deployment.md](docs/deployment.md).

## Working Agreement

This repository is the single home for the group's work, and its **commit
history is part of what is assessed**. That means:

- Commit your own work under your own account. Do not hand a teammate your
  changes to commit for you.
- Write commit messages that say *why*, not just *what*.
- You are expected to be able to explain and defend any code here, including
  why it is written the way it is. Tools that help you write it are fine;
  code you cannot account for is not.
