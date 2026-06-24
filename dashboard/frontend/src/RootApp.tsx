import App from './App';
import { useWebSocket } from './hooks/useWebSocket';

const RootApp = () => {
    useWebSocket();
    return <App />;
};

export default RootApp;

