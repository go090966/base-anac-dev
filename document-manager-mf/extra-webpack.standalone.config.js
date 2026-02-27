/**
 * Webpack config per modalità standalone (no single-spa, no SystemJS).
 * Aggiunge historyApiFallback per il routing Angular SPA.
 */
module.exports = (angularWebpackConfig, options) => {
  // Assicura che il devServer serva index.html per tutte le rotte (SPA routing)
  if (!angularWebpackConfig.devServer) {
    angularWebpackConfig.devServer = {};
  }
  angularWebpackConfig.devServer.historyApiFallback = true;

  return angularWebpackConfig;
};
