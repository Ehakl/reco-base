import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import cssText from './styles/panel.css?inline';

const container = document.createElement('div');
container.id = 'recobase-root';
document.body.appendChild(container);

const shadowRoot = container.attachShadow({ mode: 'open' });

const style = document.createElement('style');
style.textContent = cssText;
shadowRoot.appendChild(style);

const mountPoint = document.createElement('div');
shadowRoot.appendChild(mountPoint);

ReactDOM.createRoot(mountPoint).render(<App />);
