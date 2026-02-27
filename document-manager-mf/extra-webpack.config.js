const singleSpaAngularWebpack = require('single-spa-angular/lib/webpack').default;

module.exports = (angularWebpackConfig, options) => {
  const singleSpaWebpackConfig = singleSpaAngularWebpack(angularWebpackConfig, options);

  // Remove external dependencies that are not available
  // The application will use local implementations instead
  singleSpaWebpackConfig.externals = [];

  // Configure output for SystemJS module format
  singleSpaWebpackConfig.output.libraryTarget = 'system';
  singleSpaWebpackConfig.output.library = 'document-manager';

  return singleSpaWebpackConfig;
};
