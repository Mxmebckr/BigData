from pyspark import SparkContext
import re 

# Initialiser le contexte Spark
sc = SparkContext(appName="AnalyseLogsApacheRDD")

# Charger les logs depuis HDFS
log_file = "hdfs://hdfs-namenode:9000/logs/web_server.log"
logs_rdd = sc.textFile(log_file)

# Afficher les 10 premieres lignes
# print("Exemple de lignes du fichier de logs :")
# for line in logs_rdd.take(10):
#     print(line)

# Définir le pattern regex pour parser les logs
log_pattern = r'(\d+\.\d+\.\d+\.\d+)-- \[(.*?)\] "(.*?) (.*?) HTTP.*" (\d+) (\d+)'
# Fonction pour parser une ligne de log
def parse_log_line(line):
    match = re.match(log_pattern, line)
    if match:
        return (
            match.group(1), # IP
            match.group(2), # Timestamp
            match.group(3), # HTTP Method
            match.group(4), # URL
            int(match.group(5)), # HTTP Status
            int(match.group(6)) # Response Size
        )
    else:
        return None
    
# Parser les logs
parsed_logs_rdd = logs_rdd.map(parse_log_line).filter(lambda x: x is not None)

# Afficher 10 exemples
print("Exemple de logs parsés :")
for log in parsed_logs_rdd.take(10):
    print(log)

total_requests = parsed_logs_rdd.count()
print(f"Nombre total de requêtes : {total_requests}")

top_urls = parsed_logs_rdd \
    .map(lambda x: (x[3], 1)) \
    .reduceByKey(lambda a, b: a + b) \
    .takeOrdered(5, key=lambda x:-x[1])

print("Les 5 URLs les plus demandées :")
for url, count in top_urls:
    print(f"{url}: {count}")

# def top_ip_addresses(logs_rdd, n=10):
#     # Extraire les adresses IP et compter les occurrences
#     ip_counts = logs_rdd.map(lambda line: re.match(log_pattern, line).group(1))
#     ip_counts = ip_counts.map(lambda ip: (ip, 1)).reduceByKey(lambda a, b: a + b)
#     # Obtenir les n adresses IP les plus fréquentes
#     top_ips = ip_counts.takeOrdered(n, key=lambda x: -x[1])
#     return top_ips

# # Exemple d'utilisation de la nouvelle méthode

# top_ips = top_ip_addresses(logs_rdd)

# print("Les 10 adresses IP avec le plus de requêtes :")
# for ip, count in top_ips:
#     print(f"{ip}: {count} requêtes")