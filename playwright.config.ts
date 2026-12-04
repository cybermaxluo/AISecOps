import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './website/tests',
  testMatch: '**/*.spec.ts',
  fullyParallel: true,
  workers: process.env.CI ? 2 : 4,
  retries: 0,
  timeout: 90_000,
  reporter: 'list',
  use: {
    baseURL: 'http://127.0.0.1:4197/AISecOps/',
    // VitePress 预览服务实时执行最高等级 Brotli 压缩；用 gzip 避免测试被压缩耗时干扰。
    extraHTTPHeaders: { 'Accept-Encoding': 'gzip' },
    viewport: { width: 1366, height: 900 },
    trace: 'retain-on-failure'
  },
  webServer: {
    command: 'npm run preview',
    url: 'http://127.0.0.1:4197/AISecOps/',
    reuseExistingServer: !process.env.CI
  }
})
