import { ref } from 'vue'
import Keycloak from 'keycloak-js'

// 아까 설정한 Keycloak 클라이언트 정보
const keycloak = new Keycloak({
  url: 'http://localhost:8081',
  realm: 'my-service-realm',
  clientId: 'my-web-01',
})

const isInitialized = ref(false)
const isAuthenticated = ref(false)
const userProfile = ref<Record<string, any> | null>(null)

export function useKeycloak() {
  const initKeycloak = async () => {
    if (isInitialized.value) return

    try {
      // 'check-sso': 이미 로그인되어 있으면 토큰만 조용히 가져오고, 아니면 비로그인 화면 유지
      // 앱 진입 즉시 강제 로그인시키려면 'login-required' 사용
      const auth = await keycloak.init({
        onLoad: 'check-sso',
        pkceMethod: 'S256',
      })

      isAuthenticated.value = auth
      if (auth && keycloak.tokenParsed) {
        userProfile.value = keycloak.tokenParsed
      }
    } catch (err) {
      console.error('Keycloak 초기화 실패:', err)
    } finally {
      isInitialized.value = true
    }
  }

  const login = () => keycloak.login()
  const logout = () => keycloak.logout({ redirectUri: 'http://localhost:5173/' })

  // API 요청 전 토큰이 만료 임박(30초 이내)했으면 자동 갱신 후 반환
  const getValidToken = async () => {
    if (!keycloak.authenticated) return null
    await keycloak.updateToken(30)
    return keycloak.token
  }

  return {
    keycloak,
    isInitialized,
    isAuthenticated,
    userProfile,
    initKeycloak,
    login,
    logout,
    getValidToken,
  }
}