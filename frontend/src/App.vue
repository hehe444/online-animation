<script setup lang="ts">
import { RouterLink, RouterView, useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <div class="app-shell">
    <div class="ambient ambient-left"></div>
    <div class="ambient ambient-right"></div>
    <header class="app-header">
      <div class="brand-block">
        <p class="eyebrow">Otaku Streamline</p>
        <h1 class="app-title">动画下载与播放工房</h1>
        <p class="app-subtitle">从磁力任务到在线播放，保留完整状态链路，也保留一点轻柔的二次元气质。</p>
      </div>
      <div class="header-side">
        <div class="header-pill">BT -> 下载 -> 转码 -> OSS -> CDN</div>
        <nav class="app-nav">
          <RouterLink class="nav-link" :class="{ active: route.name === 'home' }" to="/">首页</RouterLink>
          <RouterLink class="nav-link" :class="{ active: route.name === 'task-list' }" to="/tasks">任务列表</RouterLink>
        </nav>
      </div>
    </header>
    <main class="app-main">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.app-shell {
  position: relative;
  min-height: 100vh;
  padding: 18px;
  color: var(--anime-text);
}

.ambient {
  position: fixed;
  pointer-events: none;
  border-radius: 999px;
  filter: blur(18px);
  opacity: 0.85;
}

.ambient-left {
  top: 120px;
  left: -40px;
  width: 220px;
  height: 220px;
  background: radial-gradient(circle, rgba(255, 226, 237, 0.2), rgba(255, 226, 237, 0));
}

.ambient-right {
  right: 2vw;
  bottom: 10vh;
  width: 280px;
  height: 280px;
  background: radial-gradient(circle, rgba(178, 171, 255, 0.14), rgba(178, 171, 255, 0));
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  margin: 0 auto;
  max-width: 1440px;
  padding: 28px 32px;
  border: 1px solid rgba(205, 172, 186, 0.24);
  border-radius: 32px;
  background: linear-gradient(180deg, rgba(255, 249, 251, 0.84), rgba(255, 246, 249, 0.58));
  box-shadow: var(--anime-shadow);
  backdrop-filter: blur(18px);
}

.brand-block {
  max-width: 720px;
}

.eyebrow {
  margin: 0 0 6px;
  font-size: 12px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--anime-primary-deep);
}

.app-title {
  margin: 0;
  font-size: clamp(28px, 4vw, 42px);
  color: var(--anime-title);
}

.app-subtitle {
  margin: 10px 0 0;
  max-width: 620px;
  color: var(--anime-text-soft);
  line-height: 1.7;
}

.header-side {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 14px;
}

.header-pill {
  padding: 10px 16px;
  border-radius: 999px;
  color: #fff7fb;
  background: linear-gradient(135deg, rgba(216, 124, 155, 0.92), rgba(143, 134, 216, 0.9));
  box-shadow: 0 12px 28px rgba(164, 92, 128, 0.26);
  font-size: 13px;
}

.app-nav {
  display: flex;
  gap: 12px;
  padding: 8px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.55);
  border: 1px solid rgba(205, 172, 186, 0.28);
}

.nav-link {
  padding: 12px 18px;
  border-radius: 999px;
  color: var(--anime-text);
  text-decoration: none;
  background: transparent;
  border: 1px solid transparent;
  transition: transform 0.2s ease, background 0.2s ease, box-shadow 0.2s ease;
}

.nav-link:hover {
  transform: translateY(-1px);
  background: rgba(255, 255, 255, 0.58);
}

.nav-link.active {
  color: var(--anime-primary-deep);
  border-color: rgba(202, 128, 156, 0.28);
  background: rgba(255, 247, 250, 0.9);
  box-shadow: 0 10px 22px rgba(177, 102, 135, 0.15);
}

.app-main {
  max-width: 1440px;
  margin: 0 auto;
  padding: 28px 0 40px;
}

@media (max-width: 768px) {
  .app-shell {
    padding: 12px;
  }

  .app-header {
    flex-direction: column;
    align-items: flex-start;
    padding: 22px 18px;
    border-radius: 24px;
  }

  .header-side {
    width: 100%;
    align-items: flex-start;
  }

  .app-main {
    padding: 18px 0 32px;
  }

  .app-nav {
    width: 100%;
    justify-content: space-between;
  }

  .nav-link {
    flex: 1;
    text-align: center;
  }
}
</style>
