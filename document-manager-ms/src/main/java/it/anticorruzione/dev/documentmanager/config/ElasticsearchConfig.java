package it.anticorruzione.dev.documentmanager.config;

import org.apache.http.HttpHost;
import org.apache.http.client.config.RequestConfig;
import org.apache.http.impl.nio.client.HttpAsyncClientBuilder;
import org.elasticsearch.client.RestClient;
import org.elasticsearch.client.RestClientBuilder;
import org.elasticsearch.client.RestHighLevelClient;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import javax.annotation.PreDestroy;
import java.io.IOException;

/**
 * Configurazione Elasticsearch per compatibilità con ES 8.x
 * Usa REST High Level Client 7.17.15 che è compatibile con ES 8.x in modalità non sicura
 * Spring Data Elasticsearch è disabilitato per evitare incompatibilità
 */
@Configuration
public class ElasticsearchConfig {

    @Value("${elasticsearch.uris:http://localhost:9200}")
    private String elasticsearchUri;

    @Value("${elasticsearch.connection-timeout:10000}")
    private int connectionTimeout;

    @Value("${elasticsearch.socket-timeout:30000}")
    private int socketTimeout;

    private RestHighLevelClient client;

    @Bean(destroyMethod = "close")
    public RestHighLevelClient elasticsearchClient() {
        // Parse URI to extract host and port
        String uri = elasticsearchUri.replace("http://", "").replace("https://", "");
        String[] parts = uri.split(":");
        String host = parts[0];
        int port = (parts.length > 1) ? Integer.parseInt(parts[1]) : 9200;

        RestClientBuilder builder = RestClient.builder(new HttpHost(host, port, "http"))
            .setRequestConfigCallback(new RestClientBuilder.RequestConfigCallback() {
                @Override
                public RequestConfig.Builder customizeRequestConfig(RequestConfig.Builder requestConfigBuilder) {
                    return requestConfigBuilder
                        .setConnectTimeout(connectionTimeout)
                        .setSocketTimeout(socketTimeout);
                }
            })
            .setHttpClientConfigCallback(new RestClientBuilder.HttpClientConfigCallback() {
                @Override
                public HttpAsyncClientBuilder customizeHttpClient(HttpAsyncClientBuilder httpClientBuilder) {
                    // Configurazione client HTTP se necessaria
                    return httpClientBuilder;
                }
            });

        client = new RestHighLevelClient(builder);
        return client;
    }

    @PreDestroy
    public void closeClient() {
        if (client != null) {
            try {
                client.close();
            } catch (IOException e) {
                // Log error
            }
        }
    }
}
