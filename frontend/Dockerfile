# --- Etape 1 : build du bundle React/TypeScript avec Vite ---
# Base Debian (et non alpine) pour la compatibilite des modules natifs de Tailwind v4.
FROM node:20 AS build
WORKDIR /app

# Manifestes d'abord (cache Docker sur npm install).
COPY package.json package-lock.json* ./
RUN npm install

# Code source, puis build statique optimise dans /app/dist.
COPY . .
RUN npm run build

# --- Etape 2 : service des fichiers statiques par nginx ---
FROM nginx:1.27-alpine
# Configuration nginx (SPA + proxy API/Socket.IO vers le backend).
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
