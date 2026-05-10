const { defineConfig } = require('@vue/cli-service');

module.exports = defineConfig({
  transpileDependencies: true,
  
  // 开发服务器配置
  devServer: {
    port: 8080,  // 前端服务端口
    proxy: {
      // 配置API代理，解决跨域问题
      '/api': {
        target: 'http://localhost:5000',  // 后端服务地址
        changeOrigin: true,
        pathRewrite: {
          '^/api': '/api'  // 重写路径
        }
      }
    }
  },
  
  // 输出目录
  outputDir: 'dist',
  
  // 静态资源目录
  assetsDir: 'static',
  
  // 生产环境关闭source map
  productionSourceMap: false,
  
  // 自定义webpack配置
  configureWebpack: {
    // 可以在这里添加额外的webpack配置
  },
  
  // CSS相关配置
  css: {
    loaderOptions: {
      // 可以在这里添加CSS预处理器的配置
    }
  }
});