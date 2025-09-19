React Admin Mock — Members (Phase 1)

This is a GitHub-ready scaffold to click through Members list/show/edit/create using React Admin with a fake REST data provider.

Run locally

```bash
cd react-admin-mock
npm install
npm run dev
```

Open the URL printed by Vite (typically http://localhost:5173).

Tech
- React + Vite
- React Admin
- ra-data-fakerest (in-memory fake REST)
- MUI (Material UI)

Structure
- `src/App.jsx`: React Admin `Admin` shell with Members resource
- `src/data/members.js`: seed data
- `src/members/MembersResource.jsx`: list/show/edit/create views

Next steps
- Add `employers`, `requisitions`, `dues` resources with similar views
- Replace fakerest with `json-server` or MirageJS if you want HTTP calls
# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Babel](https://babeljs.io/) for Fast Refresh
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.
