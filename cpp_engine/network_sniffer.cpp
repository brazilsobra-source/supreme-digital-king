#include <iostream>
#include <pcap.h>
#include <net/ethernet.h>
#include <netinet/ip.h>
#include <netinet/tcp.h>
#include <netinet/udp.h>
#include <arpa/inet.h>

using namespace std;

void packet_handler(u_char *user, const struct pcap_pkthdr *pkthdr, const u_char *packet) {
    auto *eth = (struct ether_header *)packet;
    if (ntohs(eth->ether_type) != ETHERTYPE_IP) return;

    auto *ip = (struct ip *)(packet + sizeof(struct ether_header));
    char src_ip[INET_ADDRSTRLEN], dst_ip[INET_ADDRSTRLEN];
    inet_ntop(AF_INET, &(ip->ip_src), src_ip, INET_ADDRSTRLEN);
    inet_ntop(AF_INET, &(ip->ip_dst), dst_ip, INET_ADDRSTRLEN);

    string proto = "OTHER";
    int src_port = 0, dst_port = 0;

    const u_char *l4 = packet + sizeof(struct ether_header) + ip->ip_hl * 4;
    if (ip->ip_p == IPPROTO_TCP) {
        auto *tcp = (struct tcphdr *)l4;
        src_port = ntohs(tcp->th_sport);
        dst_port = ntohs(tcp->th_dport);
        proto = "TCP";
    } else if (ip->ip_p == IPPROTO_UDP) {
        auto *udp = (struct udphdr *)l4;
        src_port = ntohs(udp->uh_sport);
        dst_port = ntohs(udp->uh_dport);
        proto = "UDP";
    }

    cout << "{";
    cout << "\"timestamp\":" << pkthdr->ts.tv_sec << "." << (pkthdr->ts.tv_usec / 1000) << ",";
    cout << "\"src\":\"" << src_ip << "\",";
    cout << "\"dst\":\"" << dst_ip << "\",";
    cout << "\"proto\":\"" << proto << "\",";
    cout << "\"len\":" << pkthdr->len << ",";
    cout << "\"src_port\":" << src_port << ",";
    cout << "\"dst_port\":" << dst_port;
    cout << "}" << endl;
    cout.flush();
}

int main(int argc, char *argv[]) {
    if (argc != 2) {
        cerr << "Usage: " << argv[0] << " <interface>" << endl;
        return 1;
    }

    char *dev = argv[1];
    char errbuf[PCAP_ERRBUF_SIZE];
    pcap_t *handle = pcap_open_live(dev, BUFSIZ, 1, 1000, errbuf);
    if (!handle) {
        cerr << "pcap_open_live failed: " << errbuf << endl;
        return 1;
    }

    pcap_loop(handle, -1, packet_handler, nullptr);
    pcap_close(handle);
    return 0;
}

