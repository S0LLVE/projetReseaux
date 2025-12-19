import dpkt # dpkt est une bibliothèque pour le traitement des paquets réseau (lire fichiers pcap)
import socket # socket est une bibliothèque pour la manipulation des adresses IP (conversion formats)
import pygeoip # pygeoip est une bibliothèque pour la géolocalisation des adresses IP (utilise une base de données GeoIP)

gi = pygeoip.GeoIP('GeoLiteCity.dat') # Charger la base de données GeoIP locale pour pouvoir géolocaliser les adresses IP
def retKML(dstip, srcip):
    dst = gi.record_by_name(dstip) # ip de destination trouvée dans la capture PCAP
    src = gi.record_by_name('92.103.197.34') # ip source fixe pour l'exemple
    try:
        dstlongitude = dst['longitude'] # chaque ip est associée à une latitude et une longitude
        dstlatitude = dst['latitude'] # extraction des coordonnée geographiques source vers destination
        srclongitude = src['longitude']
        srclatitude = src['latitude']
        kml = ( # cette chaine genere un ogjet KML compatible google Earth/mymaps qui presente : un nom(ip de destination), 
            '<Placemark>\n'
            '<name>%s</name>\n'
            '<extrude>1</extrude>\n'
            '<tessellate>1</tessellate>\n'
            '<styleUrl>#transBluePoly</styleUrl>\n'
            '<LineString>\n'
            '<coordinates>%6f,%6f\n%6f,%6f</coordinates>\n'
            '</LineString>\n'
            '</Placemark>\n'
        ) % (dstip, dstlongitude, dstlatitude, srclongitude, srclatitude)
        return kml
    except:
        return ''
def plotIPs(pcap):
    kmlPts = ''
    for (ts, buf) in pcap:
        try:
            eth = dpkt.ethernet.Ethernet(buf)
            ip = eth.data
            src = socket.inet_ntoa(ip.src)
            dst = socket.inet_ntoa(ip.dst)
            KML = retKML(dst, src)
            kmlPts += KML
        except Exception as e:
            print(f"Erreur lors du traitement des paquets: {e}")
    return kmlPts
def main():
    f = open('wire.pcap', 'rb')
    pcap = dpkt.pcap.Reader(f)
    kmlheader = '<?xml version="1.0" encoding="UTF-8"?> \n<kml xmlns="http://www.opengis.net/kml/2.2">\n<Document>\n'\
    '<Style id="transBluePoly">' \
                '<LineStyle>' \
                '<width>1.5</width>' \
                '<color>501400E6</color>' \
                '</LineStyle>' \
                '</Style>'
    kmlfooter = '</Document>\n</kml>\n'
    kmldoc = kmlheader + plotIPs(pcap) + kmlfooter
    print(kmldoc)    
if __name__ == '__main__':
    main()