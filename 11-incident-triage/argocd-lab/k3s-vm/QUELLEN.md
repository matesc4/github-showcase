**Deutsch** · [English](SOURCES.en.md)

# Herkunft und Grenzen des K3s-Versuchs

Der Versuch verwendet denselben [Ablauf](../lab.py) und dieselben Git- und Argo-Ressourcen wie das kind-Lab. Der [Supervisor](supervise.py) startet eine eigene KVM-VM mit vier virtuellen CPUs, 5.632 MiB RAM und 12 GiB virtuellem Systemlaufwerk. Es gibt keine virtuelle Netzwerkkarte, keine Weiterleitung, keine Freigabe von Host-Verzeichnissen und keinen Zugriff auf bestehende Cluster. Die virtuelle CD enthält ausschließlich die vorab überprüften Programme, Images, Manifeste und Übungsdateien. Ein zweiter serieller Kanal überträgt die ausgewählten Lab-Ergebnisse. Der Supervisor verwirft den Gast samt beschreibbarer Disk und virtueller CD am Ende. Die Höchstdauer ist 30 Minuten.

## Was wird gestartet?

1. Der [Gast](guest.py) kontrolliert seine Identität, die Laufkennung, sein Ressourcenbudget und die Dateien der nur lesbaren CD. Der [Image-Builder](source_image.py) stellt aus Python, Git und ihren Abhängigkeiten im frischen Ubuntu-Gast ein lokales Image für den schreibgeschützten Git-Dienst zusammen. Es wird nicht verteilt.
2. Der Gast richtet ein internes Dummy-Interface ein. Der einzige K3s-Knoten hat keinen Weg zum Hostnetz. Die drei Anwendungsimages werden anhand ihres Manifest-Digests in der Container-Laufzeit überprüft. Die von [Argo CD Core](https://argo-cd.readthedocs.io/en/stable/operator-manual/core/) benötigten Images dürfen nicht nachgeladen werden. Die Reconciliation-Frist ist für dieses Experiment auf 15 Sekunden ohne Jitter konfiguriert. Das ist keine garantierte Reaktionszeit.
3. Der Git-Dienst muss vor und nach den beiden Negativfällen G1 melden. Der K3s-Netzwerkcontroller kann gesperrte Pakete aktiv abweisen. Deshalb fordert der K3s-Adapter beim falschen Pod-Label und beim falschen Namespace jeweils zwei abgewiesene Verbindungen. Während jedes Negativtests muss ein berechtigter Kontroll-Pod G1 am selben Dienst abrufen. Zusätzlich wird kontrolliert, dass derselbe Git-Pod als bereiter Endpunkt gemeldet wird. Das belegt das Verhalten dieser Zugriffswege. Ein Anstieg der Firewall-Zähler war nicht zuverlässig messbar. Die ursprüngliche kind-Variante verlangt Timeouts. Die ausgehende Sperre ist nur deklariert.
4. Erst danach wird die Application erstellt. Zwischen der protokollierten Abweichung und der beobachteten Selbstheilung erfolgen ausschließlich Lesezugriffe. Der neue Commit G3 führt den gewünschten Wert zu G1 zurück. Der [Prüfer](verify_cluster.py) kontrolliert fünf Ereignisse, die Git-Stände, die gemeinsame Objektidentität, die Reihenfolge der Objektversionen und die Bereinigung. Der Test betrifft eine ConfigMap auf einem Einzelknoten.

## Eingaben und Nachvollziehbarkeit

- [Ubuntu 26.04 Server Cloud Image](https://cloud-images.ubuntu.com/releases/26.04/release/) für amd64. Die signierte Prüfsummendatei wurde mit dem Ubuntu-Cloud-Keyring abgeglichen. Der maßgebliche SHA-256-Wert steht im Laufbeleg. Das jeweils neueste Image kann abweichen.
- QEMU 10.2.1, SeaBIOS, genisoimage und Bibliotheken wurden aus [Ubuntu-Paketen](https://archive.ubuntu.com/ubuntu/) in ein privates temporäres Verzeichnis entpackt. Die [Paketprüfsummen](ubuntu-packages.sha256) wurden gegen signierte Ubuntu-Paketlisten geprüft.
- [K3s v1.37.4+k3s1](https://github.com/k3s-io/k3s/releases/tag/v1.37.4%2Bk3s1) mit dem zugehörigen [Offline-Archiv](https://docs.k3s.io/installation/airgap). Das [Argo-CD-Core-Manifest](https://github.com/argoproj/argo-cd/blob/803c55c4f03d8800ec228b9c24dd302c23df2ec1/manifests/core-install.yaml) ist auf einen Commit festgelegt.
- Das Argo-CD-Image v3.6.7 stammt von Quay. Redis 8.10.1-alpine stammt aus dem Google-Mirror des offiziellen Docker-Hub-Images. Im Gast erhält Redis den ECR-Namen aus dem Manifest als lokalen Alias. Die Gleichheit mit einem ECR-Download wurde nicht behauptet oder geprüft. Die amd64-Manifest-Digests und Archivprüfsummen stehen in [meta.json](meta.json).

## Selbst prüfen

`python -B verify_cluster.py` wertet den gespeicherten Beleg offline aus. Die Skripte für VM und Gast dienen der technischen Nachprüfung. Zu einem neuen Clusterlauf gehören auch die externen, verifizierten Werkzeuge und Images. Sie sind im Repository absichtlich nicht enthalten. Die gespeicherten Prüfsummen belegen Konsistenz und ersetzen keine unabhängige kryptografische Attestierung eines Rechners.
