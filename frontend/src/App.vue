<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useKeycloak } from '@/composables/useKeyclock'

const {
  isInitialized,
  isAuthenticated,
  userProfile,
  initKeycloak,
  login,
  logout,
  getValidToken,
} = useKeycloak()

const apiResult = ref<string>('')

onMounted(() => {
  initKeycloak()
})

// FastAPI 보호된 엔드포인트 호출 테스트
const callFastApi = async () => {
  try {
    const token = await getValidToken()
    const res = await fetch('http://localhost:8000/api/me', {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
    const data = await res.json()
    apiResult.value = JSON.stringify(data, null, 2)
  } catch (err) {
    apiResult.value = 'API 호출 실패: ' + err
  }
}
</script>

<template>
  <!-- 1단계: Keycloak 세션 확인 중 -->
  <div v-if="!isInitialized" class="container">
    <p>인증 상태를 확인하는 중입니다...</p>
  </div>

  <!-- 2단계: 비로그인 상태 메인 화면 -->
  <div v-else-if="!isAuthenticated" class="container">
    <h1>서비스 메인 화면</h1>
    <p>로그인이 필요합니다.</p>
    <button @click="login">Keycloak으로 로그인</button>
  </div>

  <!-- 3단계: 로그인 완료 상태 메인 화면 -->
  <div v-else class="container">
    <header class="header">
      <h2>환영합니다, {{ userProfile?.preferred_username }} 님!</h2>
      <button @click="logout">로그아웃</button>
    </header>

    <main>
      <p>이메일: {{ userProfile?.email }}</p>
      <button @click="callFastApi">FastAPI 인증 API 호출하기</button>
      <pre v-if="apiResult">{{ apiResult }}</pre>
    </main>
  </div>
</template>