# Deployment

The app runs on three free services, and none of them needs a payment card:

| Part | Service | Why |
| --- | --- | --- |
| Database | [Neon](https://neon.com) | Has pgvector. Render's free database is deleted after 30 days. |
| API | [Render](https://render.com) | Runs the Docker image from `backend/Dockerfile`. |
| Web app | [Vercel](https://vercel.com) | Serves the built files and forwards `/api` to Render. |

Merge the code to `main` first, because all of them read that branch. Enter passwords and keys only on the pages named here. Never put them in the code, a chat or a screenshot.

## 1. Database

1. Create a project in Neon. Choose the AWS Singapore region, which is close to the API.
2. Select **Connect**, turn **Connection pooling** off, and copy the connection string. It starts with `postgresql://`.
3. In the GitHub repository, open **Settings > Secrets and variables > Actions**, and add the string as a secret named `PRODUCTION_DATABASE_URL`.

## 2. API

1. In Render, select **New > Blueprint** and choose this repository. Render reads `render.yaml`.
2. Enter the same connection string for `DATABASE_URL`, and your Groq key for `GROQ_API_KEY`. Render generates `JWT_SECRET` itself.
3. Apply the blueprint, and wait until the service is live.
4. Compare the address of the service with the one in `frontend/vercel.json`. If they differ, change the file.
5. In the settings of the service, copy the **Deploy Hook** address. Add it on GitHub as a secret named `RENDER_DEPLOY_HOOK_URL`. Anyone who has this address can start a deployment, so keep it private.
6. On GitHub, open **Actions > Deploy** and select **Run workflow**. This creates the tables, loads the knowledge base and starts a new deployment.
7. Open `/health` on the address of the service. It should say `"status": "ok"`.

## 3. Web app

1. In Vercel, import this repository and set **Root Directory** to `frontend`. Keep the other settings.
2. Deploy, open the address and create an account.
3. To make yourself an admin, run this in the SQL editor of Neon, with your own email:

   ```sql
   UPDATE users SET role = 'admin' WHERE email = 'you@example.com';
   ```

## After that

When CI passes on `main`, the Deploy workflow updates the tables and the knowledge base, and then deploys the API. Vercel deploys the web app by itself.

## Limits of the free plans

- Render stops the API after 15 minutes without visitors. The next visit takes about a minute, and the web app explains the wait. Open the app shortly before you show it to someone.
- The API has 512 MB of memory and a tenth of a processor. That is why the models run as 8-bit ONNX files and not with PyTorch. A search takes about 5 seconds there, and the LLM needs a few more.
- Groq allows about 100 requests a day for the larger model, which is enough for about 50 questions. One person can send 25 a day.
- The request limits are kept in memory, so they reset when the API restarts. The daily limit is counted in the database.
