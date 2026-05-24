FROM node:18-alpine

WORKDIR /app

# Копирование package файлов
COPY package*.json ./

# Установка зависимостей
RUN npm install

# Копирование исходного кода
COPY . .

# Экспорт порта
EXPOSE 3000

# Запуск в режиме разработки
CMD ["npm", "run", "dev"]
